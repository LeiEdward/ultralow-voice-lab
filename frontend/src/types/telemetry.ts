export type ChannelMode =
  | 'wifi_normal'
  | 'weak_5k'
  | 'lora_sf9_fhss'
  | 'lora_sf10_long'
  | 'custom';

export type BaselineCodecType = 'opus_16k' | 'g711_64k';

export type PacketStatus = 'delivered' | 'dropped_congestion' | 'dropped_channel';

export interface ChannelPreset {
  id: ChannelMode;
  name: string;
  description: string;
  bandwidth_kbps: number;
  packet_loss_pct: number;
  max_queue_delay_ms: number;
  lora_enabled: boolean;
  lora_sf: number;
  lora_bw_hz: number;
  lora_cr_denom: number;
  default_rvq_layers: number;
  adaptive_rvq: boolean;
  simulate_fading: boolean;
  default_frames_per_packet: number;
  default_redundancy_depth: number;
}

export interface ChannelConfigInput {
  mode: ChannelMode;
  bandwidth_kbps: number;
  packet_loss_pct: number;
  max_queue_delay_ms: number;
  lora_enabled: boolean;
  lora_sf: number;
  lora_bw_hz: number;
  lora_cr_denom: number;
  rvq_layers: number;
  adaptive_rvq: boolean;
  simulate_fading: boolean;
  frames_per_packet: number;
  redundancy_depth: number;
  baseline_codec: BaselineCodecType;
  seed?: number | null;
}

export interface HealthResponse {
  status: string;
  model_id: string;
  model_loaded: boolean;
  device: string;
  sample_rate: number;
  frame_rate_hz: number;
  bits_per_code: number;
  wire_header_bytes: number;
  max_audio_duration_sec: number;
  max_upload_bytes: number;
  has_tts_sample_generator: boolean;
  lp0002: {
    band_start_mhz: number;
    band_end_mhz: number;
    min_fhss_channels: number;
    max_dwell_ms: number;
    dts_min_bw_hz: number;
  };
  presets: ChannelPreset[];
}

export interface LoraPhysicsMetrics {
  sf: number;
  bw_hz: number;
  cr_denom: number;
  payload_bytes: number;
  t_sym_ms: number;
  t_preamble_ms: number;
  payload_symbols: number;
  toa_ms: number;
  raw_bitrate_bps: number;
  board_sensitivity_dbm: number;
  link_budget_db: number;
  lp0002_mode: string;
  lp0002_dwell_compliant: boolean;
  fhss_channels: number;
}

export interface PacketTrace {
  seq: number;
  t_send_ms: number;
  payload_bytes: number;
  wire_bytes: number;
  rvq_layers: number;
  status: PacketStatus;
  queue_delay_ms: number;
  lora_toa_ms: number;
  fhss_freq_mhz: number | null;
  simulated_snr_db: number;
  dwell_compliant?: boolean;
  recovered_by_redundancy?: boolean;
}

export interface AudioTrackResult {
  label: string;
  wav_base64: string;
  waveform_peaks: number[];
  wire_bitrate_bps: number;
  payload_bitrate_bps: number;
  total_wire_bytes: number;
  total_packets: number;
  delivered_packets: number;
  recovered_packets?: number;
  dropped_congestion: number;
  dropped_channel: number;
  delivery_rate_pct: number;
  effective_survival_pct?: number;
}

export interface AbTestResponse {
  duration_sec: number;
  sample_rate: number;
  compression_ratio_vs_g711: number;
  encode_ms: number;
  decode_ms: number;
  rtf: number;
  rvq_layer_histogram: Record<string, number>;
  lora_physics: LoraPhysicsMetrics | null;
  original: {
    wav_base64: string;
    waveform_peaks: number[];
    pcm_bitrate_bps: number;
  };
  baseline: AudioTrackResult;
  ai: AudioTrackResult;
  ai_traces: PacketTrace[];
}

export interface LiveCallMessage {
  type: 'system' | 'voice_turn' | 'voice_turn_ack' | 'error';
  room_id?: string;
  sender?: string;
  is_self?: boolean;
  autoplay?: boolean;
  timestamp_ms?: number;
  message?: string;
  peer_count?: number;
  wav_base64?: string;
  duration_sec?: number;
  wire_bytes?: number;
  wire_bitrate_bps?: number;
  encode_ms?: number;
  decode_ms?: number;
  delivered_packets?: number;
  recovered_packets?: number;
  effective_survival_pct?: number;
  total_packets?: number;
  max_toa_ms?: number;
  dwell_compliant?: boolean;
  traces?: PacketTrace[];
}
