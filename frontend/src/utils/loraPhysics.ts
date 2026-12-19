import type { ChannelConfigInput, HealthResponse, LoraPhysicsMetrics } from '../types/telemetry';

export interface LoraPreviewInput {
  sf: number;
  bwHz: number;
  crDenom: number;
  rvqLayers: number;
  framesPerPacket: number;
  redundancyDepth?: number;
  redundancyLayers?: number;
  bitsPerCode?: number;
  headerBytes?: number;
  maxDwellMs?: number;
  minFhssChannels?: number;
  dtsMinBwHz?: number;
}

/**
 * Exact Semtech AN1200.13 LoRa Time-on-Air & Taiwan NCC LP0002 section 5.8.1.5 preview
 * (mirrored with backend/channel_sim.py & codec_mimi.py).
 */
export function previewLoraPhysics(input: LoraPreviewInput): LoraPhysicsMetrics {
  const {
    sf,
    bwHz,
    crDenom,
    rvqLayers,
    framesPerPacket,
    redundancyDepth = 0,
    redundancyLayers = 4,
    bitsPerCode = 11,
    headerBytes = 5,
    maxDwellMs = 400,
    minFhssChannels = 10,
    dtsMinBwHz = 500_000,
  } = input;

  const redDepth = Math.max(0, Math.min(redundancyDepth, 2));
  const redLayers = redDepth > 0 ? Math.min(redundancyLayers, rvqLayers) : 0;
  const totalBits =
    rvqLayers * framesPerPacket * bitsPerCode +
    redDepth * redLayers * framesPerPacket * bitsPerCode;
  const payloadOnlyBytes = Math.ceil(totalBits / 8);
  const wireBytes = payloadOnlyBytes + headerBytes + redDepth;

  const tSymMs = (Math.pow(2, sf) / bwHz) * 1000;
  const lowDataRateOpt = tSymMs >= 16.0 ? 1 : 0;
  const tPreambleMs = (8 + 4.25) * tSymMs;

  const numerator = 8 * wireBytes - 4 * sf + 28 + 16;
  const denominator = 4 * (sf - 2 * lowDataRateOpt);
  const payloadSymbols = 8 + Math.max(Math.ceil(numerator / denominator) * crDenom, 0);
  const toaMs = tPreambleMs + payloadSymbols * tSymMs;

  const rawBitrateBps = sf * (bwHz / Math.pow(2, sf)) * (4.0 / crDenom);
  const snrReqDb = -7.5 - 2.5 * (sf - 7);
  const noiseFloorDbm = -174.0 + 10.0 * Math.log10(bwHz);
  const boardSensitivityDbm = noiseFloorDbm + 7.5 + snrReqDb;
  const linkBudgetDb = 22.0 + 2.0 * (3.0 - 1.5) - boardSensitivityDbm;

  const isDts = bwHz >= dtsMinBwHz;
  const dtsKhz = Math.round(dtsMinBwHz / 1000);
  const lp0002Mode = isDts
    ? `DTS 數位調變（6 dB 頻寬 >= ${dtsKhz} kHz，可固定單頻）`
    : `FHSS 跳頻（須 >= ${minFhssChannels} 頻道且單頻停留 <= ${maxDwellMs} ms）`;

  return {
    sf,
    bw_hz: bwHz,
    cr_denom: crDenom,
    payload_bytes: wireBytes,
    t_sym_ms: Number(tSymMs.toFixed(3)),
    t_preamble_ms: Number(tPreambleMs.toFixed(2)),
    payload_symbols: payloadSymbols,
    toa_ms: Number(toaMs.toFixed(2)),
    raw_bitrate_bps: Number(rawBitrateBps.toFixed(1)),
    board_sensitivity_dbm: Number(boardSensitivityDbm.toFixed(1)),
    link_budget_db: Number(linkBudgetDb.toFixed(1)),
    lp0002_mode: lp0002Mode,
    lp0002_dwell_compliant: isDts ? true : toaMs <= maxDwellMs,
    fhss_channels: isDts ? 1 : minFhssChannels,
  };
}

export function buildLoraPreview(
  config: Pick<
    ChannelConfigInput,
    'lora_sf' | 'lora_bw_hz' | 'lora_cr_denom' | 'rvq_layers' | 'frames_per_packet' | 'redundancy_depth'
  >,
  health: HealthResponse | null,
): LoraPhysicsMetrics {
  return previewLoraPhysics({
    sf: config.lora_sf,
    bwHz: config.lora_bw_hz,
    crDenom: config.lora_cr_denom,
    rvqLayers: config.rvq_layers,
    framesPerPacket: config.frames_per_packet,
    redundancyDepth: config.redundancy_depth,
    bitsPerCode: health?.bits_per_code ?? 11,
    headerBytes: health?.wire_header_bytes ?? 5,
    maxDwellMs: health?.lp0002.max_dwell_ms ?? 400,
    minFhssChannels: health?.lp0002.min_fhss_channels ?? 10,
    dtsMinBwHz: health?.lp0002.dts_min_bw_hz ?? 500_000,
  });
}
