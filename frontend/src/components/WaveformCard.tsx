import { useEffect, useMemo } from 'react';
import { base64WavToObjectUrl } from '../utils/wavRecorder';

interface WaveformCardProps {
  title: string;
  badgeText: string;
  variant: 'neutral' | 'ai' | 'bad';
  wavBase64: string;
  peaks: number[];
  metaItems: string[];
}

export function WaveformCard({
  title,
  badgeText,
  variant,
  wavBase64,
  peaks,
  metaItems,
}: WaveformCardProps) {
  const audioUrl = useMemo(() => base64WavToObjectUrl(wavBase64), [wavBase64]);

  useEffect(() => {
    return () => {
      URL.revokeObjectURL(audioUrl);
    };
  }, [audioUrl]);

  const barColor =
    variant === 'ai'
      ? '#10b981'
      : variant === 'bad'
        ? '#f43f5e'
        : '#38bdf8';

  const cardClass =
    variant === 'ai'
      ? 'wave-card highlight-ai'
      : variant === 'bad'
        ? 'wave-card highlight-bad'
        : 'wave-card';

  const badgeClass =
    variant === 'ai'
      ? 'wave-badge ai'
      : variant === 'bad'
        ? 'wave-badge warn'
        : 'wave-badge';

  return (
    <div className={cardClass}>
      <div className="wave-card-head">
        <h3 className="wave-title">{title}</h3>
        <span className={badgeClass}>{badgeText}</span>
      </div>

      <div className="wave-canvas-wrap" aria-label={`${title} 波形`}>
        {peaks.map((amp, idx) => {
          const pct = Math.max(6, Math.min(100, Math.round(amp * 100)));
          return (
            <div
              key={idx}
              className="wave-bar"
              style={{
                height: `${pct}%`,
                backgroundColor: barColor,
                opacity: amp < 0.02 ? 0.2 : 0.9,
              }}
            />
          );
        })}
      </div>

      <audio controls preload="metadata" src={audioUrl} />

      <div className="wave-meta">
        {metaItems.map((item, idx) => (
          <span key={idx}>{item}</span>
        ))}
      </div>
    </div>
  );
}
