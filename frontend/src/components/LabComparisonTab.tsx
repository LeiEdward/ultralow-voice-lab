import { useEffect, useRef, useState } from 'react';
import {
  Activity,
  Mic,
  Play,
  Radio,
  Sparkles,
  Square,
  Upload,
  Volume2,
} from 'lucide-react';
import type {
  AbTestResponse,
  BaselineCodecType,
  ChannelConfigInput,
  ChannelPreset,
  HealthResponse,
} from '../types/telemetry';
import { buildLoraPreview } from '../utils/loraPhysics';
import { extractApiError, WavMicrophoneRecorder } from '../utils/wavRecorder';
import { RvqTimelineChart } from './RvqTimelineChart';
import { WaveformCard } from './WaveformCard';

interface LabComparisonTabProps {
  health: HealthResponse | null;
  config: ChannelConfigInput;
  isActive: boolean;
  onConfigChange: (next: ChannelConfigInput) => void;
  onInferenceComplete: () => void;
}

const DEFAULT_SAMPLE_TEXT =
  '測試一二三，台北信義區松壽路十一號，聯絡電話零九一二三四五六七八，目前位於無電信訊號地下室。';

export function LabComparisonTab({
  health,
  config,
  isActive,
  onConfigChange,
  onInferenceComplete,
}: LabComparisonTabProps) {
  const recorderRef = useRef<WavMicrophoneRecorder | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [audioLabel, setAudioLabel] = useState<string>('');
  const [sampleText, setSampleText] = useState<string>(DEFAULT_SAMPLE_TEXT);
  const [isGeneratingSample, setIsGeneratingSample] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<AbTestResponse | null>(null);

  const presets = health?.presets ?? [];
  const bpsPerLayer = (health?.bits_per_code ?? 11) * (health?.frame_rate_hz ?? 12.5);
  const maxDwellMs = health?.lp0002.max_dwell_ms ?? 400;
  const maxUploadBytes = health?.max_upload_bytes ?? 15 * 1024 * 1024;
  const maxDurationSec = health?.max_audio_duration_sec ?? 25;

  // Release microphone on unmount or tab switch
  useEffect(() => {
    if (!isActive && isRecording) {
      recorderRef.current?.abort();
      recorderRef.current = null;
      setIsRecording(false);
    }
  }, [isActive, isRecording]);

  useEffect(() => {
    return () => {
      recorderRef.current?.abort();
      recorderRef.current = null;
    };
  }, []);

  const applyPreset = (preset: ChannelPreset) => {
    onConfigChange({
      ...config,
      mode: preset.id,
      bandwidth_kbps: preset.bandwidth_kbps,
      packet_loss_pct: preset.packet_loss_pct,
      max_queue_delay_ms: preset.max_queue_delay_ms,
      lora_enabled: preset.lora_enabled,
      lora_sf: preset.lora_sf,
      lora_bw_hz: preset.lora_bw_hz,
      lora_cr_denom: preset.lora_cr_denom,
      rvq_layers: preset.default_rvq_layers,
      adaptive_rvq: preset.adaptive_rvq,
      simulate_fading: preset.simulate_fading,
      frames_per_packet: preset.default_frames_per_packet,
      redundancy_depth: preset.default_redundancy_depth,
    });
  };

  const stopRecordingAndCapture = async () => {
    const rec = recorderRef.current;
    recorderRef.current = null;
    setIsRecording(false);
    if (!rec) return;
    try {
      const { blob, durationSec } = await rec.stop();
      setAudioBlob(blob);
      setAudioLabel(`麥克風錄音（${durationSec.toFixed(1)} 秒 WAV）`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : String(err));
    }
  };

  const handleToggleRecord = async () => {
    setErrorMsg(null);
    if (isRecording) {
      await stopRecordingAndCapture();
      return;
    }

    try {
      const rec = new WavMicrophoneRecorder();
      recorderRef.current = rec;
      await rec.start({
        maxDurationSec,
        onAutoStop: () => {
          void stopRecordingAndCapture();
        },
      });
      setIsRecording(true);
    } catch (err) {
      recorderRef.current?.abort();
      recorderRef.current = null;
      setIsRecording(false);
      setErrorMsg(err instanceof Error ? err.message : String(err));
    }
  };

  const handleFilePick = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setErrorMsg(null);
    if (file.size > maxUploadBytes) {
      setErrorMsg(`檔案超過大小上限（最大 ${Math.round(maxUploadBytes / (1024 * 1024))} MB）`);
      return;
    }
    setAudioBlob(file);
    setAudioLabel(`已載入檔案：${file.name}（${(file.size / 1024).toFixed(1)} KB）`);
  };

  const handleGenerateSample = async () => {
    setErrorMsg(null);
    setIsGeneratingSample(true);
    try {
      const res = await fetch('/api/sample-speech', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: sampleText.trim() || DEFAULT_SAMPLE_TEXT }),
      });
      if (!res.ok) {
        const msg = await extractApiError(res);
        throw new Error(`產生測試語音失敗：${msg}`);
      }
      const blob = await res.blob();
      setAudioBlob(blob);
      setAudioLabel(`系統中文實測語音（${(blob.size / 1024).toFixed(1)} KB WAV）`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : String(err));
    } finally {
      setIsGeneratingSample(false);
    }
  };

  const handleRunAbTest = async () => {
    if (!audioBlob) {
      setErrorMsg('請先錄音、上傳音檔，或點「產生中文實測語音」');
      return;
    }
    setErrorMsg(null);
    setIsRunning(true);
    try {
      const form = new FormData();
      form.append('audio', audioBlob, 'input.wav');
      form.append('config_json', JSON.stringify(config));

      const res = await fetch('/api/ab-test', {
        method: 'POST',
        body: form,
      });
      if (!res.ok) {
        const msg = await extractApiError(res);
        throw new Error(`實測執行失敗：${msg}`);
      }
      const data = (await res.json()) as AbTestResponse;
      setResult(data);
      onInferenceComplete();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : String(err));
    } finally {
      setIsRunning(false);
    }
  };

  const updateLoraSettings = (partial: Partial<ChannelConfigInput>) => {
    const merged: ChannelConfigInput = {
      ...config,
      ...partial,
      mode: 'custom',
    };
    if (merged.lora_enabled) {
      const safeSf = Math.min(10, Math.max(7, merged.lora_sf));
      merged.lora_sf = safeSf;
      const preview = buildLoraPreview(merged, health);
      merged.bandwidth_kbps = Number((preview.raw_bitrate_bps / 1000).toFixed(2));
      merged.max_queue_delay_ms = Math.min(2000, Math.max(350, Math.ceil(preview.toa_ms * 2.2)));
    }
    onConfigChange(merged);
  };

  const loraPreview = config.lora_enabled ? buildLoraPreview(config, health) : null;

  return (
    <div>
      {errorMsg && <div className="error-banner">{errorMsg}</div>}

      <div className="panel">
        <div className="panel-header">
          <h2 className="panel-title">
            <Radio size={17} /> 步驟一：選擇通道環境與台灣 920 MHz 物理參數
          </h2>
        </div>

        <div className="preset-grid">
          {presets.map((preset) => (
            <button
              key={preset.id}
              type="button"
              className={`preset-card ${config.mode === preset.id ? 'selected' : ''}`}
              onClick={() => applyPreset(preset)}
            >
              <div className="preset-name">{preset.name}</div>
              <div className="preset-desc">{preset.description}</div>
            </button>
          ))}
        </div>

        <div className="controls-grid">
          <div className="control-group">
            <div className="control-label">
              <span>通道可用頻寬上限</span>
              <span className="control-value">{config.bandwidth_kbps.toFixed(1)} kbps</span>
            </div>
            <input
              type="range"
              min={1.0}
              max={128.0}
              step={0.5}
              value={Math.min(128, config.bandwidth_kbps)}
              disabled={config.lora_enabled}
              onChange={(e) =>
                onConfigChange({
                  ...config,
                  mode: 'custom',
                  bandwidth_kbps: Number(e.target.value),
                })
              }
            />
          </div>

          <div className="control-group">
            <div className="control-label">
              <span>無線通道隨機丟包率</span>
              <span className="control-value">{config.packet_loss_pct.toFixed(0)} %</span>
            </div>
            <input
              type="range"
              min={0}
              max={35}
              step={1}
              value={config.packet_loss_pct}
              onChange={(e) =>
                onConfigChange({
                  ...config,
                  packet_loss_pct: Number(e.target.value),
                })
              }
            />
          </div>

          <div className="control-group">
            <div className="control-label">
              <span>AI 上限 RVQ 層數</span>
              <span className="control-value">
                {config.rvq_layers} 層（{Math.round(config.rvq_layers * bpsPerLayer).toLocaleString()} bps）
              </span>
            </div>
            <select
              value={config.rvq_layers}
              onChange={(e) => updateLoraSettings({ rvq_layers: Number(e.target.value) })}
            >
              <option value={8}>
                8 層 RVQ（{Math.round(8 * bpsPerLayer).toLocaleString()} bps，完整音質）
              </option>
              <option value={6}>
                6 層 RVQ（{Math.round(6 * bpsPerLayer).toLocaleString()} bps，平衡模式）
              </option>
              <option value={4}>
                4 層 RVQ（{Math.round(4 * bpsPerLayer).toLocaleString()} bps，遠距低碼率）
              </option>
            </select>
          </div>

          <div className="control-group">
            <div className="control-label">
              <span>帶內語意冗餘備份（抗連丟）</span>
              <span className="control-value">{config.redundancy_depth}x 備份</span>
            </div>
            <select
              value={config.redundancy_depth}
              onChange={(e) =>
                updateLoraSettings({ redundancy_depth: Number(e.target.value) })
              }
            >
              <option value={0}>關閉（最低碼率，單包即遺失）</option>
              <option value={1}>1x 備份（抗單包丟失，適 920 MHz LoRa）</option>
              <option value={2}>2x 備份（抗連續 2 包突發丟失，適 5 kbps 弱網）</option>
            </select>
          </div>

          <div className="control-group">
            <div className="control-label">
              <span>傳統通話對照基準</span>
              <span className="control-value">
                {config.baseline_codec === 'opus_16k' ? 'Opus 16k' : 'G.711 64k'}
              </span>
            </div>
            <select
              value={config.baseline_codec}
              onChange={(e) =>
                onConfigChange({
                  ...config,
                  baseline_codec: e.target.value as BaselineCodecType,
                })
              }
            >
              <option value="opus_16k">現代網路通話（Opus 16 kbps / 20 ms）</option>
              <option value="g711_64k">傳統電信語音（G.711 64 kbps / 20 ms）</option>
            </select>
          </div>

          <div className="control-group">
            <label className="toggle-row">
              <span>啟用跨層動態 RVQ 剝離（依訊噪比在上限內降層）</span>
              <input
                type="checkbox"
                checked={config.adaptive_rvq}
                onChange={(e) =>
                  onConfigChange({ ...config, adaptive_rvq: e.target.checked })
                }
              />
            </label>
            <label className="toggle-row">
              <span>模擬中段訊號深衰落（-9 dB）</span>
              <input
                type="checkbox"
                checked={config.simulate_fading}
                onChange={(e) =>
                  onConfigChange({ ...config, simulate_fading: e.target.checked })
                }
              />
            </label>
          </div>

          <div className="control-group">
            <label className="toggle-row">
              <span>套用台灣 920 MHz LoRa 物理層</span>
              <input
                type="checkbox"
                checked={config.lora_enabled}
                onChange={(e) => updateLoraSettings({ lora_enabled: e.target.checked })}
              />
            </label>
            {config.lora_enabled && (
              <div style={{ display: 'flex', gap: '8px', marginTop: '4px' }}>
                <select
                  value={config.lora_sf}
                  onChange={(e) => updateLoraSettings({ lora_sf: Number(e.target.value) })}
                >
                  <option value={7}>SF7</option>
                  <option value={8}>SF8</option>
                  <option value={9}>SF9</option>
                  <option value={10}>SF10</option>
                </select>
                <select
                  value={config.lora_bw_hz}
                  onChange={(e) => updateLoraSettings({ lora_bw_hz: Number(e.target.value) })}
                >
                  <option value={125000}>BW 125 kHz</option>
                  <option value={250000}>BW 250 kHz</option>
                  <option value={500000}>BW 500 kHz</option>
                </select>
              </div>
            )}
          </div>
        </div>

        {loraPreview && (
          <div
            className={`lora-banner ${loraPreview.lp0002_dwell_compliant ? '' : 'non-compliant'}`}
          >
            <div>
              <strong>台灣 NCC LP0002 物理預覽：</strong>
              {loraPreview.lp0002_mode}
            </div>
            <div className="mono">
              單包 {loraPreview.payload_bytes} B ｜ ToA {loraPreview.toa_ms} ms ｜ 鏈路預算{' '}
              {loraPreview.link_budget_db} dB ｜{' '}
              {loraPreview.lp0002_dwell_compliant
                ? `合規 (<= ${maxDwellMs} ms)`
                : `超時 (> ${maxDwellMs} ms，請降層或調寬頻寬)`}
            </div>
          </div>
        )}
      </div>

      <div className="panel">
        <div className="panel-header">
          <h2 className="panel-title">
            <Volume2 size={17} /> 步驟二：輸入測試語音（錄音／上傳／產生中文實測句）
          </h2>
          {audioLabel && (
            <span className="mono" style={{ fontSize: '0.78rem', color: 'var(--accent-cyan)' }}>
              {audioLabel}
            </span>
          )}
        </div>

        <div style={{ marginBottom: '12px', display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <input
            type="text"
            className="text-input"
            maxLength={240}
            style={{ flex: 1, minWidth: '260px' }}
            value={sampleText}
            onChange={(e) => setSampleText(e.target.value)}
            placeholder="輸入中文測試句（建議含電話號碼與路名以測試專有名詞保真度）"
          />
          {health?.has_tts_sample_generator && (
            <button
              type="button"
              className="btn"
              disabled={isGeneratingSample || isRecording}
              onClick={handleGenerateSample}
            >
              <Sparkles size={16} />
              {isGeneratingSample ? '合成中...' : '產生中文實測語音'}
            </button>
          )}
        </div>

        <div className="action-bar">
          <button
            type="button"
            className={`btn ${isRecording ? 'btn-recording' : ''}`}
            onClick={handleToggleRecord}
            disabled={isRunning}
          >
            {isRecording ? <Square size={16} /> : <Mic size={16} />}
            {isRecording ? '停止錄音' : `麥克風錄音（最長 ${maxDurationSec} 秒）`}
          </button>

          <button
            type="button"
            className="btn"
            onClick={() => fileInputRef.current?.click()}
            disabled={isRecording || isRunning}
          >
            <Upload size={16} /> 上傳 WAV / MP3 / M4A
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept="audio/*"
            style={{ display: 'none' }}
            onChange={handleFilePick}
          />

          <button
            type="button"
            className="btn btn-primary"
            disabled={!audioBlob || isRecording || isRunning}
            onClick={handleRunAbTest}
          >
            <Play size={16} />
            {isRunning ? 'Kyutai Mimi 真實編解碼＋通道模擬中...' : '開始 A/B 實測對比'}
          </button>
        </div>
      </div>

      {result && (
        <>
          <div className="metrics-strip">
            <div className="metric-box">
              <div className="metric-title">AI 實測線路碼率</div>
              <div className="metric-num ok">{Math.round(result.ai.wire_bitrate_bps)} bps</div>
              <div className="metric-sub">
                負載（含冗餘）{Math.round(result.ai.payload_bitrate_bps)} bps（總計 {result.ai.total_wire_bytes} B）
              </div>
            </div>

            <div className="metric-box">
              <div className="metric-title">相對傳統 64k 壓縮倍數</div>
              <div className="metric-num ok">{result.compression_ratio_vs_g711.toFixed(1)}×</div>
              <div className="metric-sub">
                傳統對照組線路需 {(result.baseline.wire_bitrate_bps / 1000).toFixed(1)} kbps
              </div>
            </div>

            <div className="metric-box">
              <div className="metric-title">AI 語音還原率 vs 傳統存活</div>
              <div className="metric-num">
                <span style={{ color: 'var(--accent-emerald)' }}>
                  {(result.ai.effective_survival_pct ?? result.ai.delivery_rate_pct).toFixed(0)}%
                </span>
                {' / '}
                <span style={{ color: 'var(--accent-rose)' }}>
                  {result.baseline.delivery_rate_pct.toFixed(0)}%
                </span>
              </div>
              <div className="metric-sub">
                AI 實體存活 {result.ai.delivery_rate_pct.toFixed(0)}%
                {(result.ai.recovered_packets ?? 0) > 0
                  ? ` ＋ 冗餘救回 ${result.ai.recovered_packets} 包`
                  : ''}
              </div>
            </div>

            <div className="metric-box">
              <div className="metric-title">端側 AI 即時推論倍率 (RTF)</div>
              <div className={`metric-num ${result.rtf < 0.8 ? 'ok' : 'warn'}`}>
                {result.rtf.toFixed(2)}×
              </div>
              <div className="metric-sub">
                編碼 {Math.round(result.encode_ms)} ms ＋ 解碼 {Math.round(result.decode_ms)} ms（音長{' '}
                {result.duration_sec.toFixed(1)} s）
              </div>
            </div>

            {result.lora_physics && (
              <div className="metric-box">
                <div className="metric-title">920 MHz 單包空中時間 ToA</div>
                <div
                  className={`metric-num ${
                    result.lora_physics.lp0002_dwell_compliant ? 'ok' : 'bad'
                  }`}
                >
                  {result.lora_physics.toa_ms} ms
                </div>
                <div className="metric-sub">
                  {result.lora_physics.lp0002_dwell_compliant
                    ? `符合 NCC <= ${maxDwellMs} ms`
                    : `超出 ${maxDwellMs} ms 上限`}
                </div>
              </div>
            )}
          </div>

          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">
                <Activity size={17} /> 三軌真實並排試聽對比（相同頻寬上限與丟包率）
              </h2>
            </div>

            <div className="tracks-grid">
              <WaveformCard
                title="1. 原始未壓縮語音"
                badgeText={`${Math.round(result.original.pcm_bitrate_bps / 1000)} kbps PCM`}
                variant="neutral"
                wavBase64={result.original.wav_base64}
                peaks={result.original.waveform_peaks}
                metaItems={[
                  `取樣率 ${result.sample_rate} Hz`,
                  `音長 ${result.duration_sec.toFixed(2)} 秒`,
                ]}
              />

              <WaveformCard
                title={`2. ${result.baseline.label}`}
                badgeText={`存活 ${result.baseline.delivery_rate_pct.toFixed(0)}%`}
                variant="bad"
                wavBase64={result.baseline.wav_base64}
                peaks={result.baseline.waveform_peaks}
                metaItems={[
                  `線路 ${(result.baseline.wire_bitrate_bps / 1000).toFixed(1)} kbps`,
                  `擁塞/超限丟包 ${result.baseline.dropped_congestion}/${result.baseline.total_packets}`,
                  `通道丟包 ${result.baseline.dropped_channel}`,
                ]}
              />

              <WaveformCard
                title={`3. ${result.ai.label}`}
                badgeText={`語音完整 ${(result.ai.effective_survival_pct ?? result.ai.delivery_rate_pct).toFixed(0)}%`}
                variant="ai"
                wavBase64={result.ai.wav_base64}
                peaks={result.ai.waveform_peaks}
                metaItems={[
                  `線路 ${Math.round(result.ai.wire_bitrate_bps)} bps`,
                  `總封包 ${result.ai.total_wire_bytes} B`,
                  `救回 ${result.ai.recovered_packets ?? 0} 包`,
                  `擁塞丟包 ${result.ai.dropped_congestion}`,
                ]}
              />
            </div>
          </div>

          <RvqTimelineChart
            traces={result.ai_traces}
            bpsPerLayer={bpsPerLayer}
            rvqHistogram={result.rvq_layer_histogram}
          />
        </>
      )}
    </div>
  );
}
