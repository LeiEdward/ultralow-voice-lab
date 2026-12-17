import type { PacketTrace } from '../types/telemetry';

interface RvqTimelineChartProps {
  traces: PacketTrace[];
  bpsPerLayer: number;
  rvqHistogram: Record<string, number>;
}

export function RvqTimelineChart({
  traces,
  bpsPerLayer,
  rvqHistogram,
}: RvqTimelineChartProps) {
  if (traces.length === 0) return null;

  const histSummary = Object.entries(rvqHistogram)
    .sort((a, b) => Number.parseInt(b[0], 10) - Number.parseInt(a[0], 10))
    .map(([tier, count]) => `${tier}: ${count} 包`)
    .join(' ｜ ');

  return (
    <div className="panel">
      <div className="panel-header">
        <h3 className="panel-title">動態 RVQ 層數剝離、封包投遞與 920 MHz 跳頻時間軸</h3>
        <span className="mono" style={{ fontSize: '0.76rem', color: 'var(--text-secondary)' }}>
          共 {traces.length} 包{histSummary ? `（${histSummary}）` : ''}
        </span>
      </div>

      <div className="timeline-wrap">
        {traces.map((t) => {
          const heightPct =
            t.rvq_layers >= 8 ? 100 : t.rvq_layers >= 6 ? 72 : 45;

          const recovered = Boolean(t.recovered_by_redundancy);
          const color =
            recovered
              ? '#38bdf8'
              : t.status === 'dropped_congestion'
                ? '#f43f5e'
                : t.status === 'dropped_channel'
                  ? '#fb923c'
                  : t.rvq_layers >= 8
                    ? '#10b981'
                    : t.rvq_layers >= 6
                      ? '#22d3ee'
                      : '#f59e0b';

          const tooltip = [
            `#${t.seq} (${t.t_send_ms} ms)`,
            `RVQ: ${t.rvq_layers} 層`,
            `Wire: ${t.wire_bytes} B`,
            `SNR: ${t.simulated_snr_db} dB`,
            t.fhss_freq_mhz ? `FHSS: ${t.fhss_freq_mhz} MHz` : null,
            t.lora_toa_ms > 0 ? `ToA: ${t.lora_toa_ms} ms` : null,
            `狀態: ${recovered ? 'dropped -> 帶內 4L 冗餘救回' : t.status}`,
          ]
            .filter(Boolean)
            .join(' | ');

          return (
            <div key={t.seq} className="timeline-col" title={tooltip}>
              <div
                className="timeline-bar"
                style={{
                  height: `${heightPct}%`,
                  backgroundColor: color,
                  opacity: t.status === 'delivered' ? 0.95 : recovered ? 0.78 : 0.35,
                  border:
                    t.status === 'delivered'
                      ? 'none'
                      : recovered
                        ? '1px solid #38bdf8'
                        : '1px dashed rgba(244,63,94,0.9)',
                }}
              />
              <span className="timeline-tick">{t.rvq_layers}L</span>
            </div>
          );
        })}
      </div>

      <div className="legend-row">
        <span className="legend-item">
          <span className="legend-swatch" style={{ background: '#10b981' }} />
          8 層 RVQ（{Math.round(8 * bpsPerLayer).toLocaleString()} bps，完整音質）
        </span>
        <span className="legend-item">
          <span className="legend-swatch" style={{ background: '#22d3ee' }} />
          6 層 RVQ（{Math.round(6 * bpsPerLayer).toLocaleString()} bps，平衡模式）
        </span>
        <span className="legend-item">
          <span className="legend-swatch" style={{ background: '#f59e0b' }} />
          4 層 RVQ（{Math.round(4 * bpsPerLayer).toLocaleString()} bps，抗衰落模式）
        </span>
        <span className="legend-item">
          <span className="legend-swatch" style={{ background: '#38bdf8' }} />
          丟包後由帶內 4L 語意冗餘救回
        </span>
        <span className="legend-item">
          <span className="legend-swatch" style={{ background: '#fb923c', opacity: 0.55 }} />
          未救回丟包（端側漸弱 PLC 補全）
        </span>
        <span className="legend-item">
          <span className="legend-swatch" style={{ background: '#f43f5e', opacity: 0.55 }} />
          限速逾時或違規停留丟包
        </span>
      </div>
    </div>
  );
}
