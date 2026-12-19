import { useEffect, useRef, useState } from 'react';
import { Mic, PhoneCall, PhoneOff, Radio, Square } from 'lucide-react';
import type { ChannelConfigInput, HealthResponse, LiveCallMessage } from '../types/telemetry';
import { base64WavToObjectUrl, blobToBase64, WavMicrophoneRecorder } from '../utils/wavRecorder';

interface LiveWalkieTabProps {
  health: HealthResponse | null;
  config: ChannelConfigInput;
  isActive: boolean;
  onInferenceComplete: () => void;
}

interface LogEntry extends LiveCallMessage {
  id: string;
  audioUrl?: string;
}

const MAX_LOG_ENTRIES = 40;

export function LiveWalkieTab({
  health,
  config,
  isActive,
  onInferenceComplete,
}: LiveWalkieTabProps) {
  const [roomId, setRoomId] = useState('tw-920-lab');
  const [callsign, setCallsign] = useState(() => `Node-${Math.floor(100 + Math.random() * 900)}`);
  const [loopback, setLoopback] = useState(true);
  const [connected, setConnected] = useState(false);
  const [peerCount, setPeerCount] = useState(0);
  const [isTalking, setIsTalking] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);

  const wsRef = useRef<WebSocket | null>(null);
  const recorderRef = useRef<WavMicrophoneRecorder | null>(null);
  const activeAudioRef = useRef<HTMLAudioElement | null>(null);
  const maxDurationSec = health?.max_audio_duration_sec ?? 25;

  // Abort active mic capture when leaving the Live tab (keep WS room alive!)
  useEffect(() => {
    if (!isActive && isTalking) {
      recorderRef.current?.abort();
      recorderRef.current = null;
      setIsTalking(false);
    }
  }, [isActive, isTalking]);

  useEffect(() => {
    return () => {
      recorderRef.current?.abort();
      recorderRef.current = null;
      wsRef.current?.close();
      wsRef.current = null;
      activeAudioRef.current?.pause();
      activeAudioRef.current = null;
      setLogs((prev) => {
        prev.forEach((item) => {
          if (item.audioUrl) URL.revokeObjectURL(item.audioUrl);
        });
        return [];
      });
    };
  }, []);

  const appendLog = (entry: LogEntry) => {
    setLogs((prev) => {
      const next = [entry, ...prev];
      if (next.length > MAX_LOG_ENTRIES) {
        const evicted = next.slice(MAX_LOG_ENTRIES);
        evicted.forEach((old) => {
          if (old.audioUrl) URL.revokeObjectURL(old.audioUrl);
        });
        return next.slice(0, MAX_LOG_ENTRIES);
      }
      return next;
    });
  };

  const connectRoom = () => {
    setErrorMsg(null);
    if (wsRef.current) {
      const stale = wsRef.current;
      wsRef.current = null;
      stale.close();
    }

    const cleanRoom = roomId.trim() || 'tw-920-lab';
    const wsProto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${wsProto}//${window.location.host}/ws/call/${encodeURIComponent(cleanRoom)}?sender=${encodeURIComponent(callsign.trim() || 'Node')}`;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      if (wsRef.current !== ws) return;
      setConnected(true);
    };

    ws.onclose = () => {
      if (wsRef.current !== ws) return;
      wsRef.current = null;
      recorderRef.current?.abort();
      recorderRef.current = null;
      setIsTalking(false);
      setIsSending(false);
      setConnected(false);
      setPeerCount(0);
    };

    ws.onerror = () => {
      if (wsRef.current !== ws) return;
      setErrorMsg('WebSocket 連線失敗，請確認後端服務正在運行');
    };

    ws.onmessage = (event) => {
      if (wsRef.current !== ws) return;
      try {
        const msg = JSON.parse(event.data as string) as LiveCallMessage;
        if (typeof msg.peer_count === 'number') {
          setPeerCount(msg.peer_count);
        }

        let audioUrl: string | undefined;
        if ((msg.type === 'voice_turn' || msg.type === 'voice_turn_ack') && msg.wav_base64) {
          audioUrl = base64WavToObjectUrl(msg.wav_base64);
          if (msg.autoplay) {
            activeAudioRef.current?.pause();
            const audio = new Audio(audioUrl);
            activeAudioRef.current = audio;
            void audio.play().catch(() => {
              // Browser autoplay policy may require manual click
            });
          }
          onInferenceComplete();
        }

        if (msg.type === 'voice_turn_ack') {
          setIsSending(false);
        } else if (msg.type === 'error') {
          setIsSending(false);
          if (msg.message) setErrorMsg(msg.message);
        }

        appendLog({
          ...msg,
          id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
          audioUrl,
        });
      } catch {
        setIsSending(false);
        setErrorMsg('收到無法解析的通道封包');
      }
    };
  };

  const disconnectRoom = () => {
    recorderRef.current?.abort();
    recorderRef.current = null;
    setIsTalking(false);
    setIsSending(false);
    if (wsRef.current) {
      const active = wsRef.current;
      wsRef.current = null;
      active.close();
    }
    setConnected(false);
    setPeerCount(0);
  };

  const finishAndSendTurn = async () => {
    const rec = recorderRef.current;
    recorderRef.current = null;
    setIsTalking(false);
    if (!rec) return;

    try {
      const { blob } = await rec.stop();
      const ws = wsRef.current;
      if (!ws || ws.readyState !== WebSocket.OPEN) {
        setErrorMsg('連線已中斷，無法送出剛剛的語音');
        return;
      }

      setIsSending(true);
      const audioBase64 = await blobToBase64(blob);

      if (wsRef.current !== ws || ws.readyState !== WebSocket.OPEN) {
        setIsSending(false);
        setErrorMsg('連線於封裝期間中斷，語音未送出');
        return;
      }

      // Use a fresh random seed per PTT turn to exercise live RF variance
      const turnConfig: ChannelConfigInput = {
        ...config,
        seed: Math.floor(Math.random() * 0x7fffffff),
      };

      ws.send(
        JSON.stringify({
          type: 'voice_turn',
          sender: callsign.trim() || 'Node',
          loopback,
          audio_base64: audioBase64,
          config: turnConfig,
        }),
      );
    } catch (err) {
      setIsSending(false);
      setErrorMsg(err instanceof Error ? err.message : String(err));
    }
  };

  const togglePushToTalk = async () => {
    setErrorMsg(null);
    // Allow stopping active mic capture even if WebSocket disconnected mid-speech
    if (isTalking) {
      await finishAndSendTurn();
      return;
    }

    if (!connected || !wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) {
      setErrorMsg('請先連線進入對講頻道');
      return;
    }

    try {
      const rec = new WavMicrophoneRecorder();
      recorderRef.current = rec;
      await rec.start({
        maxDurationSec,
        onAutoStop: () => {
          void finishAndSendTurn();
        },
      });
      setIsTalking(true);
    } catch (err) {
      recorderRef.current?.abort();
      recorderRef.current = null;
      setIsTalking(false);
      setErrorMsg(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <div>
      {errorMsg && <div className="error-banner">{errorMsg}</div>}

      <div className="panel">
        <div className="panel-header">
          <h2 className="panel-title">
            <Radio size={17} /> 即時雙人／多裝置超低碼率對講通話室（WebSocket + 真實 11-bit 封包）
          </h2>
          <span className="mono" style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
            目前通道：{config.lora_enabled ? `920 MHz LoRa SF${config.lora_sf}` : `${config.bandwidth_kbps} kbps`} ｜ 丟包 {config.packet_loss_pct}%
          </span>
        </div>

        <p style={{ marginTop: 0, fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
          開啟兩個瀏覽器分頁（或用同一 Wi-Fi 下的另一台電腦／手機開啟本網址），輸入相同頻道名稱即可實測「經真實 Mimi 11-bit 封裝＋模擬無線通道傳輸後」的即時語音對講。切回左側分頁調整通道參數不會中斷目前對講連線。
        </p>

        <div className="controls-grid" style={{ marginBottom: '14px' }}>
          <div className="control-group">
            <div className="control-label">
              <span>頻道代碼</span>
            </div>
            <input
              type="text"
              className="text-input"
              maxLength={64}
              value={roomId}
              disabled={connected}
              onChange={(e) => setRoomId(e.target.value)}
            />
          </div>

          <div className="control-group">
            <div className="control-label">
              <span>呼號（節點名稱）</span>
            </div>
            <input
              type="text"
              className="text-input"
              maxLength={48}
              value={callsign}
              disabled={connected}
              onChange={(e) => setCallsign(e.target.value)}
            />
          </div>

          <div className="control-group" style={{ justifyContent: 'center' }}>
            <label className="toggle-row">
              <span>單人測試：本機環回播放收到的壓縮音</span>
              <input
                type="checkbox"
                checked={loopback}
                onChange={(e) => setLoopback(e.target.checked)}
              />
            </label>
          </div>
        </div>

        <div className="action-bar">
          {!connected ? (
            <button type="button" className="btn btn-primary" onClick={connectRoom}>
              <PhoneCall size={16} /> 連線進入通話頻道
            </button>
          ) : (
            <>
              <button
                type="button"
                className={`btn ${isTalking ? 'btn-recording' : 'btn-primary'}`}
                disabled={isSending && !isTalking}
                onClick={togglePushToTalk}
              >
                {isTalking ? <Square size={16} /> : <Mic size={16} />}
                {isTalking
                  ? '停止發話並透過模擬通道送出'
                  : isSending
                    ? '封裝與模擬無線發射中...'
                    : '按一下開始講話（PTT 半雙工）'}
              </button>

              <button type="button" className="btn btn-danger" onClick={disconnectRoom}>
                <PhoneOff size={16} /> 離開頻道（線上節點：{peerCount}）
              </button>
            </>
          )}
        </div>
      </div>

      <div className="panel">
        <div className="panel-header">
          <h3 className="panel-title">即時射頻封包與 920 MHz 跳頻收發日誌</h3>
          <span className="mono" style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
            最新 {logs.length} 筆紀錄
          </span>
        </div>

        {logs.length === 0 ? (
          <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)', padding: '12px 0' }}>
            尚未有通話封包紀錄。連線後點擊「按一下開始講話」測試即時收發。
          </div>
        ) : (
          <div className="log-list">
            {logs.map((entry) => (
              <div key={entry.id} className="log-item">
                {entry.type === 'system' ? (
                  <div className="mono" style={{ color: 'var(--accent-cyan)' }}>
                    [系統] {entry.message}
                  </div>
                ) : entry.type === 'error' ? (
                  <div className="mono" style={{ color: 'var(--accent-rose)' }}>
                    [錯誤] {entry.message}
                  </div>
                ) : (
                  <>
                    <div className="log-meta">
                      <span>
                        {entry.is_self ? '本機發射：' : '接收節點：'}
                        <strong>{entry.sender}</strong>（{entry.duration_sec?.toFixed(1)} s）
                      </span>
                      <span>
                        總線長 {entry.wire_bytes} B ｜ {Math.round(entry.wire_bitrate_bps ?? 0)} bps ｜ 完整度{' '}
                        {entry.effective_survival_pct !== undefined
                          ? `${entry.effective_survival_pct.toFixed(0)}%（實體 ${entry.delivered_packets}/${entry.total_packets}${(entry.recovered_packets ?? 0) > 0 ? `＋救回 ${entry.recovered_packets}` : ''}）`
                          : `${entry.delivered_packets}/${entry.total_packets} 包`} ｜ 編解碼{' '}
                        {Math.round((entry.encode_ms ?? 0) + (entry.decode_ms ?? 0))} ms
                        {entry.max_toa_ms && entry.max_toa_ms > 0
                          ? ` ｜ 最大 ToA ${entry.max_toa_ms} ms (${entry.dwell_compliant ? '合規' : '超時'})`
                          : ''}
                      </span>
                    </div>

                    {entry.audioUrl && (
                      <audio controls src={entry.audioUrl} style={{ width: '100%', height: '34px' }} />
                    )}

                    {entry.traces && entry.traces.length > 0 && (
                      <div className="hop-chips">
                        {entry.traces.map((t) => (
                          <span
                            key={t.seq}
                            className={`hop-chip ${
                              t.status === 'delivered'
                                ? 'delivered'
                                : t.recovered_by_redundancy
                                  ? 'recovered'
                                  : 'dropped'
                            }`}
                          >
                            #{t.seq} {t.rvq_layers}L {t.wire_bytes}B
                            {t.recovered_by_redundancy ? ' [4L救回]' : ''}
                            {t.fhss_freq_mhz ? ` @${t.fhss_freq_mhz}MHz` : ''}
                          </span>
                        ))}
                      </div>
                    )}
                  </>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
