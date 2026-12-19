/**
 * Pure Web Audio API microphone recorder with strict resource cleanup, abort(),
 * Safari AudioContext resume, and max-duration safety guard.
 */
export class WavMicrophoneRecorder {
  private audioContext: AudioContext | null = null;
  private stream: MediaStream | null = null;
  private sourceNode: MediaStreamAudioSourceNode | null = null;
  private processorNode: ScriptProcessorNode | null = null;
  private chunks: Float32Array[] = [];
  private recordedSamples = 0;
  private sampleRate = 24000;
  private recording = false;

  public async start(options?: {
    maxDurationSec?: number;
    onAutoStop?: () => void;
  }): Promise<void> {
    if (this.recording) return;
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error('瀏覽器不支援麥克風存取（請透過 localhost 或 HTTPS 開啟）');
    }

    this.chunks = [];
    this.recordedSamples = 0;
    const maxDurationSec = options?.maxDurationSec ?? 25;

    try {
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      });

      const AudioCtx =
        window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      this.audioContext = new AudioCtx();
      if (this.audioContext.state === 'suspended') {
        await this.audioContext.resume();
      }
      this.sampleRate = this.audioContext.sampleRate;
      const maxSamples = Math.floor(this.sampleRate * maxDurationSec);

      this.sourceNode = this.audioContext.createMediaStreamSource(this.stream);
      this.processorNode = this.audioContext.createScriptProcessor(4096, 1, 1);
      this.processorNode.onaudioprocess = (event: AudioProcessingEvent) => {
        if (!this.recording) return;
        const inputData = event.inputBuffer.getChannelData(0);
        this.chunks.push(new Float32Array(inputData));
        this.recordedSamples += inputData.length;
        if (this.recordedSamples >= maxSamples) {
          this.recording = false;
          options?.onAutoStop?.();
        }
      };

      this.sourceNode.connect(this.processorNode);
      this.processorNode.connect(this.audioContext.destination);
      this.recording = true;
    } catch (err) {
      this.abort();
      throw err;
    }
  }

  public abort(): void {
    this.recording = false;
    if (this.processorNode) {
      try {
        this.processorNode.disconnect();
      } catch {
        // Ignore disconnect errors on torn-down nodes
      }
      this.processorNode.onaudioprocess = null;
      this.processorNode = null;
    }
    if (this.sourceNode) {
      try {
        this.sourceNode.disconnect();
      } catch {
        // Ignore
      }
      this.sourceNode = null;
    }
    if (this.stream) {
      this.stream.getTracks().forEach((track) => track.stop());
      this.stream = null;
    }
    if (this.audioContext) {
      const ctx = this.audioContext;
      this.audioContext = null;
      void ctx.close().catch(() => {
        // Ignore close errors
      });
    }
    this.chunks = [];
    this.recordedSamples = 0;
  }

  public async stop(): Promise<{ blob: Blob; durationSec: number }> {
    this.recording = false;
    const capturedChunks = this.chunks;
    const capturedRate = this.sampleRate;
    this.chunks = [];
    this.recordedSamples = 0;

    if (this.processorNode) {
      this.processorNode.disconnect();
      this.processorNode.onaudioprocess = null;
      this.processorNode = null;
    }
    if (this.sourceNode) {
      this.sourceNode.disconnect();
      this.sourceNode = null;
    }
    if (this.stream) {
      this.stream.getTracks().forEach((track) => track.stop());
      this.stream = null;
    }
    if (this.audioContext) {
      const ctx = this.audioContext;
      this.audioContext = null;
      await ctx.close().catch(() => {
        // Ignore close errors
      });
    }

    const totalSamples = capturedChunks.reduce((sum, arr) => sum + arr.length, 0);
    if (totalSamples === 0) {
      throw new Error('沒有錄到聲音，請確認麥克風權限並至少錄製 0.5 秒');
    }

    const merged = new Float32Array(totalSamples);
    let offset = 0;
    for (const chunk of capturedChunks) {
      merged.set(chunk, offset);
      offset += chunk.length;
    }

    const wavBuffer = encodeFloat32ToWav(merged, capturedRate);
    return {
      blob: new Blob([wavBuffer], { type: 'audio/wav' }),
      durationSec: totalSamples / capturedRate,
    };
  }
}

function encodeFloat32ToWav(samples: Float32Array, sampleRate: number): ArrayBuffer {
  const bytesPerSample = 2;
  const dataLength = samples.length * bytesPerSample;
  const buffer = new ArrayBuffer(44 + dataLength);
  const view = new DataView(buffer);

  writeAscii(view, 0, 'RIFF');
  view.setUint32(4, 36 + dataLength, true);
  writeAscii(view, 8, 'WAVE');
  writeAscii(view, 12, 'fmt ');
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * bytesPerSample, true);
  view.setUint16(32, bytesPerSample, true);
  view.setUint16(34, 16, true);
  writeAscii(view, 36, 'data');
  view.setUint32(40, dataLength, true);

  let offset = 44;
  for (let i = 0; i < samples.length; i += 1) {
    const clamped = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, clamped < 0 ? clamped * 0x8000 : clamped * 0x7fff, true);
    offset += 2;
  }

  return buffer;
}

function writeAscii(view: DataView, offset: number, text: string): void {
  for (let i = 0; i < text.length; i += 1) {
    view.setUint8(offset + i, text.charCodeAt(i));
  }
}

export async function blobToBase64(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const result = reader.result;
      if (typeof result !== 'string') {
        reject(new Error('無法轉換音訊資料'));
        return;
      }
      const commaIndex = result.indexOf(',');
      resolve(commaIndex >= 0 ? result.slice(commaIndex + 1) : result);
    };
    reader.onerror = () => reject(reader.error || new Error('讀取音訊失敗'));
    reader.readAsDataURL(blob);
  });
}

export function base64WavToObjectUrl(wavBase64: string): string {
  const binary = atob(wavBase64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  const blob = new Blob([bytes], { type: 'audio/wav' });
  return URL.createObjectURL(blob);
}

export async function extractApiError(res: Response): Promise<string> {
  const text = await res.text();
  try {
    const parsed = JSON.parse(text) as { detail?: unknown };
    if (typeof parsed.detail === 'string') {
      return parsed.detail;
    }
    if (Array.isArray(parsed.detail) && parsed.detail.length > 0) {
      const first = parsed.detail[0] as { msg?: string };
      if (first?.msg) return first.msg;
    }
  } catch {
    // Plain-text error body
  }
  return text || `HTTP ${res.status}`;
}
