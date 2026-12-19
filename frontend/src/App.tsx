import { useCallback, useEffect, useRef, useState } from 'react';
import { Radio, RefreshCw, SlidersHorizontal, Waves } from 'lucide-react';
import { LabComparisonTab } from './components/LabComparisonTab';
import { LiveWalkieTab } from './components/LiveWalkieTab';
import type { ChannelConfigInput, HealthResponse } from './types/telemetry';

type ActiveTab = 'lab' | 'live';

const INITIAL_CONFIG: ChannelConfigInput = {
  mode: 'weak_5k',
  bandwidth_kbps: 5.0,
  packet_loss_pct: 20.0,
  max_queue_delay_ms: 350.0,
  lora_enabled: false,
  lora_sf: 9,
  lora_bw_hz: 250_000,
  lora_cr_denom: 5,
  rvq_layers: 8,
  adaptive_rvq: true,
  simulate_fading: true,
  frames_per_packet: 3,
  redundancy_depth: 2,
  baseline_codec: 'opus_16k',
};

export function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>('lab');
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [config, setConfig] = useState<ChannelConfigInput>(INITIAL_CONFIG);
  const initializedFromPresetRef = useRef(false);

  const fetchHealth = useCallback(async () => {
    try {
      const res = await fetch('/api/health');
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}`);
      }
      const data = (await res.json()) as HealthResponse;
      setHealth(data);
      setHealthError(null);
      if (!initializedFromPresetRef.current) {
        initializedFromPresetRef.current = true;
        const defaultPreset = data.presets.find((p) => p.id === 'weak_5k') ?? data.presets[0];
        if (defaultPreset) {
          setConfig((prev) => ({
            ...prev,
            mode: defaultPreset.id,
            bandwidth_kbps: defaultPreset.bandwidth_kbps,
            packet_loss_pct: defaultPreset.packet_loss_pct,
            max_queue_delay_ms: defaultPreset.max_queue_delay_ms,
            lora_enabled: defaultPreset.lora_enabled,
            lora_sf: defaultPreset.lora_sf,
            lora_bw_hz: defaultPreset.lora_bw_hz,
            lora_cr_denom: defaultPreset.lora_cr_denom,
            rvq_layers: defaultPreset.default_rvq_layers,
            adaptive_rvq: defaultPreset.adaptive_rvq,
            simulate_fading: defaultPreset.simulate_fading,
            frames_per_packet: defaultPreset.default_frames_per_packet,
            redundancy_depth: defaultPreset.default_redundancy_depth,
          }));
        }
      }
    } catch (err) {
      setHealthError(err instanceof Error ? err.message : String(err));
    }
  }, []);

  useEffect(() => {
    void fetchHealth();
  }, [fetchHealth]);

  const bpsPerLayer = (health?.bits_per_code ?? 11) * (health?.frame_rate_hz ?? 12.5);
  const minBps = Math.round(4 * bpsPerLayer);
  const maxBps = Math.round(8 * bpsPerLayer);

  const dotClass = healthError
    ? 'status-dot error'
    : health?.model_loaded
      ? 'status-dot ready'
      : 'status-dot';

  const statusText = healthError
    ? `後端連線異常 (${healthError})`
    : health
      ? `${health.model_id} · ${health.device.toUpperCase()} · ${health.sample_rate / 1000} kHz (${health.model_loaded ? '已就緒' : '首次執行載入'})`
      : '連線後端引擎中...';

  return (
    <div className="app-shell">
      <header className="top-header">
        <div className="brand-title">
          <div className="brand-badge">
            <Waves size={22} />
          </div>
          <div>
            <h1>UltraLow Voice Lab</h1>
            <p className="brand-subtitle">
              端側因果 AI 超低碼率語音（{minBps}–{maxBps.toLocaleString()} bps）× 弱網與台灣 920 MHz LoRa 實測原型
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div className="status-pill">
            <span className={dotClass} />
            <span>{statusText}</span>
          </div>
          {healthError && (
            <button
              type="button"
              className="btn"
              style={{ padding: '6px 10px', fontSize: '0.78rem' }}
              onClick={() => void fetchHealth()}
            >
              <RefreshCw size={14} /> 重試
            </button>
          )}
        </div>
      </header>

      <nav className="tab-bar" aria-label="功能切換">
        <button
          type="button"
          className={`tab-btn ${activeTab === 'lab' ? 'active' : ''}`}
          onClick={() => setActiveTab('lab')}
        >
          <SlidersHorizontal size={16} /> A/B 弱網與 LoRa 對比實驗室
        </button>
        <button
          type="button"
          className={`tab-btn ${activeTab === 'live' ? 'active' : ''}`}
          onClick={() => setActiveTab('live')}
        >
          <Radio size={16} /> 即時雙人對講通話室
        </button>
      </nav>

      {/* Keep both tabs mounted so switching tabs to adjust RF params preserves an active WS call */}
      <div style={{ display: activeTab === 'lab' ? 'block' : 'none' }}>
        <LabComparisonTab
          health={health}
          config={config}
          isActive={activeTab === 'lab'}
          onConfigChange={setConfig}
          onInferenceComplete={() => void fetchHealth()}
        />
      </div>
      <div style={{ display: activeTab === 'live' ? 'block' : 'none' }}>
        <LiveWalkieTab
          health={health}
          config={config}
          isActive={activeTab === 'live'}
          onInferenceComplete={() => void fetchHealth()}
        />
      </div>
    </div>
  );
}
