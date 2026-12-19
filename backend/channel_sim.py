"""Physical RF / weak-network channel simulator and Taiwan NCC LP0002 verifier."""

from __future__ import annotations

import math
import random
import time
from dataclasses import asdict, dataclass
from typing import Literal

from config import CONFIG

ChannelMode = Literal["wifi_normal", "weak_5k", "lora_sf9_fhss", "lora_sf10_long", "custom"]
PacketStatus = Literal["delivered", "dropped_congestion", "dropped_channel"]


@dataclass(frozen=True)
class LoraPhysicsMetrics:
    sf: int
    bw_hz: float
    cr_denom: int
    payload_bytes: int
    t_sym_ms: float
    t_preamble_ms: float
    payload_symbols: int
    toa_ms: float
    raw_bitrate_bps: float
    board_sensitivity_dbm: float
    link_budget_db: float
    lp0002_mode: str
    lp0002_dwell_compliant: bool
    fhss_channels: int


@dataclass(frozen=True)
class ChannelPreset:
    id: ChannelMode
    name: str
    description: str
    bandwidth_kbps: float
    packet_loss_pct: float
    max_queue_delay_ms: float
    lora_enabled: bool
    lora_sf: int
    lora_bw_hz: float
    lora_cr_denom: int
    default_rvq_layers: int
    adaptive_rvq: bool
    simulate_fading: bool
    default_frames_per_packet: int = 6
    default_redundancy_depth: int = 0


@dataclass(frozen=True)
class ChannelConfig:
    mode: ChannelMode = "weak_5k"
    bandwidth_kbps: float = 5.0
    packet_loss_pct: float = 20.0
    max_queue_delay_ms: float = 350.0
    lora_enabled: bool = False
    lora_sf: int = 9
    lora_bw_hz: float = 250_000.0
    lora_cr_denom: int = 5
    rvq_layers: int = 8
    adaptive_rvq: bool = True
    simulate_fading: bool = False
    frames_per_packet: int = 4
    redundancy_depth: int = 1  # Number of previous packets piggybacked at coarse 4L RVQ (0..2)
    redundancy_layers: int = 4
    seed: int | None = None


@dataclass
class SimulatedPacketTrace:
    seq: int
    t_send_ms: float
    payload_bytes: int
    wire_bytes: int
    rvq_layers: int
    status: PacketStatus
    queue_delay_ms: float
    lora_toa_ms: float
    fhss_freq_mhz: float | None
    simulated_snr_db: float
    dwell_compliant: bool = True
    recovered_by_redundancy: bool = False


def compute_lora_raw_bitrate_bps(sf: int, bw_hz: float, cr_denom: int) -> float:
    return sf * (bw_hz / (2**sf)) * (4.0 / cr_denom)


def get_channel_presets() -> list[ChannelPreset]:
    sf9_raw_kbps = compute_lora_raw_bitrate_bps(9, 250_000.0, 5) / 1000.0
    sf10_raw_kbps = compute_lora_raw_bitrate_bps(10, 250_000.0, 5) / 1000.0

    return [
        ChannelPreset(
            id="weak_5k",
            name="5 kbps 弱網（20% 突發丟包）",
            description="模擬電梯、地下室、飛機 Wi-Fi 或限速漫遊（含 2 層帶內語意冗餘救包）",
            bandwidth_kbps=5.0,
            packet_loss_pct=20.0,
            max_queue_delay_ms=350.0,
            lora_enabled=False,
            lora_sf=9,
            lora_bw_hz=250_000.0,
            lora_cr_denom=5,
            default_rvq_layers=8,
            adaptive_rvq=True,
            simulate_fading=True,
            default_frames_per_packet=3,
            default_redundancy_depth=2,
        ),
        ChannelPreset(
            id="lora_sf9_fhss",
            name="台灣 920 MHz LoRa SF9（10 頻道 FHSS）",
            description="符合 NCC LP0002 §5.8.1.5 跳頻規範（BW 250 kHz、單頻停留 <= 400 ms，含 1 層帶內語意冗餘）",
            bandwidth_kbps=round(sf9_raw_kbps, 2),
            packet_loss_pct=10.0,
            max_queue_delay_ms=480.0,
            lora_enabled=True,
            lora_sf=9,
            lora_bw_hz=250_000.0,
            lora_cr_denom=5,
            default_rvq_layers=6,
            adaptive_rvq=True,
            simulate_fading=True,
            default_frames_per_packet=4,
            default_redundancy_depth=1,
        ),
        ChannelPreset(
            id="lora_sf10_long",
            name="台灣 920 MHz LoRa SF10 遠距",
            description="高點視距 15–30 km 級鏈路預算（約 152.5 dB），剝離至 4 層 RVQ（550 bps）",
            bandwidth_kbps=round(sf10_raw_kbps, 2),
            packet_loss_pct=15.0,
            max_queue_delay_ms=800.0,
            lora_enabled=True,
            lora_sf=10,
            lora_bw_hz=250_000.0,
            lora_cr_denom=5,
            default_rvq_layers=4,
            adaptive_rvq=True,
            simulate_fading=True,
            default_frames_per_packet=6,
            default_redundancy_depth=0,
        ),
        ChannelPreset(
            id="wifi_normal",
            name="正常 Wi-Fi / 4G 基準",
            description="高頻寬無丟包對照組，用來檢驗純 AI 編碼器本身的人聲保真度",
            bandwidth_kbps=128.0,
            packet_loss_pct=0.0,
            max_queue_delay_ms=200.0,
            lora_enabled=False,
            lora_sf=9,
            lora_bw_hz=250_000.0,
            lora_cr_denom=5,
            default_rvq_layers=8,
            adaptive_rvq=False,
            simulate_fading=False,
            default_frames_per_packet=4,
            default_redundancy_depth=0,
        ),
    ]


def compute_lora_physics(
    sf: int,
    bw_hz: float,
    cr_denom: int,
    payload_bytes: int,
    preamble_symbols: int = 8,
    crc: bool = True,
    explicit_header: bool = True,
    tx_power_dbm: float = 22.0,
    antenna_gain_dbi: float = 3.0,
    board_loss_db: float = 1.5,
) -> LoraPhysicsMetrics:
    """Exact Semtech AN1200.13 LoRa Time-on-Air and SX1262 board-level link budget (SF7..SF12)."""
    if sf < 7 or sf > 12:
        raise ValueError(f"SX1262 LoRa SF must be in 7..12, got {sf}")
    if bw_hz <= 0:
        raise ValueError(f"Bandwidth must be positive: {bw_hz}")
    if cr_denom not in (5, 6, 7, 8):
        raise ValueError(f"Coding rate denominator must be 5..8, got {cr_denom}")

    t_sym_ms = (2**sf) / bw_hz * 1000.0
    low_data_rate_opt = 1 if t_sym_ms >= 16.0 else 0
    t_preamble_ms = (preamble_symbols + 4.25) * t_sym_ms

    numerator = (
        8 * payload_bytes
        - 4 * sf
        + 28
        + (16 if crc else 0)
        - (0 if explicit_header else 20)
    )
    denominator = 4 * (sf - 2 * low_data_rate_opt)
    payload_symbols = 8 + max(math.ceil(numerator / denominator) * cr_denom, 0)
    toa_ms = t_preamble_ms + payload_symbols * t_sym_ms

    raw_bitrate_bps = compute_lora_raw_bitrate_bps(sf, bw_hz, cr_denom)

    # SX1262 board-level sensitivity: thermal noise + effective NF (7.5 dB incl. switch loss) + SNR_req(SF)
    snr_req_db = -7.5 - 2.5 * (sf - 7)
    noise_floor_dbm = -174.0 + 10.0 * math.log10(bw_hz)
    effective_nf_db = 7.5
    board_sensitivity_dbm = noise_floor_dbm + effective_nf_db + snr_req_db

    link_budget_db = tx_power_dbm + 2.0 * (antenna_gain_dbi - board_loss_db) - board_sensitivity_dbm

    is_dts = bw_hz >= CONFIG.lp0002_dts_min_bw_hz
    dts_khz = int(round(CONFIG.lp0002_dts_min_bw_hz / 1000.0))
    lp0002_mode = (
        f"DTS 數位調變（6 dB 頻寬 >= {dts_khz} kHz，可固定單頻）"
        if is_dts
        else f"FHSS 跳頻（須 >= {CONFIG.lp0002_min_fhss_channels} 頻道且單頻停留 <= {CONFIG.lp0002_max_dwell_ms:.0f} ms）"
    )
    dwell_compliant = True if is_dts else (toa_ms <= CONFIG.lp0002_max_dwell_ms)

    return LoraPhysicsMetrics(
        sf=sf,
        bw_hz=bw_hz,
        cr_denom=cr_denom,
        payload_bytes=payload_bytes,
        t_sym_ms=round(t_sym_ms, 3),
        t_preamble_ms=round(t_preamble_ms, 2),
        payload_symbols=payload_symbols,
        toa_ms=round(toa_ms, 2),
        raw_bitrate_bps=round(raw_bitrate_bps, 1),
        board_sensitivity_dbm=round(board_sensitivity_dbm, 1),
        link_budget_db=round(link_budget_db, 1),
        lp0002_mode=lp0002_mode,
        lp0002_dwell_compliant=dwell_compliant,
        fhss_channels=1 if is_dts else CONFIG.lp0002_min_fhss_channels,
    )


class TaiwanFhssScheduler:
    """Pseudo-random equal-usage FHSS hop scheduler inside Taiwan 920-925 MHz ISM band."""

    def __init__(self, num_channels: int | None = None, seed: int = 922) -> None:
        self.num_channels = max(num_channels or CONFIG.lp0002_min_fhss_channels, CONFIG.lp0002_min_fhss_channels)
        span = CONFIG.lp0002_band_end_mhz - CONFIG.lp0002_band_start_mhz
        step = span / max(self.num_channels - 1, 1)
        self.channels = [
            round(CONFIG.lp0002_band_start_mhz + i * step, 3)
            for i in range(self.num_channels)
        ]
        self._rng = random.Random(seed)
        self._epoch_order: list[float] = []
        self._cursor = 0

    def next_frequency_mhz(self) -> float:
        if self._cursor >= len(self._epoch_order):
            self._epoch_order = list(self.channels)
            self._rng.shuffle(self._epoch_order)
            self._cursor = 0
        freq = self._epoch_order[self._cursor]
        self._cursor += 1
        return freq


def select_adaptive_rvq_layers(
    config: ChannelConfig,
    packet_index: int,
    total_packets: int,
    bits_per_code: int = 11,
    frame_rate_hz: float = 12.5,
) -> tuple[int, float]:
    """Cross-layer RVQ pruning controller respecting user ceiling, SNR, and LP0002 dwell time."""
    progress = packet_index / max(total_packets - 1, 1)

    if config.lora_enabled:
        base_snr = -4.0 if config.lora_sf <= 9 else -11.0
    elif config.bandwidth_kbps <= 6.0:
        base_snr = 4.0
    else:
        base_snr = 20.0

    fade_db = 0.0
    if config.simulate_fading and total_packets >= 4:
        bell = math.sin(math.pi * progress) ** 2
        fade_db = -9.0 * bell

    inst_snr_db = round(base_snr + fade_db, 1)

    ceiling = config.rvq_layers if config.rvq_layers in (4, 6, 8) else 8
    if not config.adaptive_rvq:
        return ceiling, inst_snr_db

    # Honor user's configured maximum RVQ tier as the upper bound
    candidates = [k for k in (8, 6, 4) if k <= ceiling] or [4]
    header_bytes = CONFIG.wire_header_bytes
    red_depth = max(0, min(config.redundancy_depth, 2))
    red_layers = max(1, min(config.redundancy_layers, 4)) if red_depth > 0 else 0
    red_bits_per_pkt = red_depth * red_layers * config.frames_per_packet * bits_per_code

    if config.lora_enabled:
        # Allow up to 62% airtime when carrying piggyback redundancy (still well under 400 ms LP0002 cap)
        packet_interval_ms = (config.frames_per_packet / frame_rate_hz) * 1000.0
        duty_ratio = 0.62 if red_depth > 0 else 0.45
        airtime_cap_ms = min(
            CONFIG.lp0002_max_dwell_ms,
            packet_interval_ms * duty_ratio,
            config.max_queue_delay_ms,
        )
        for k in candidates:
            total_bits = k * config.frames_per_packet * bits_per_code + red_bits_per_pkt
            wire_bytes = math.ceil(total_bits / 8) + header_bytes + red_depth
            phys = compute_lora_physics(
                sf=config.lora_sf,
                bw_hz=config.lora_bw_hz,
                cr_denom=config.lora_cr_denom,
                payload_bytes=wire_bytes,
            )
            snr_ok = (
                (k == 8 and inst_snr_db >= -6.0)
                or (k == 6 and inst_snr_db >= -10.5)
                or (k == 4)
            )
            if phys.lp0002_dwell_compliant and phys.toa_ms <= airtime_cap_ms and snr_ok:
                return k, inst_snr_db
        return 4, inst_snr_db

    loss_factor = max(1.0 - config.packet_loss_pct / 100.0, 0.25)
    effective_bps = config.bandwidth_kbps * 1000.0 * loss_factor * 0.80
    for k in candidates:
        total_bits = k * config.frames_per_packet * bits_per_code + red_bits_per_pkt
        wire_bytes = math.ceil(total_bits / 8) + header_bytes + red_depth
        k_bps = wire_bytes * 8.0 * (frame_rate_hz / config.frames_per_packet)
        snr_ok = (
            (k == 8 and inst_snr_db >= 1.5)
            or (k == 6 and inst_snr_db >= -2.5)
            or (k == 4)
        )
        if k_bps <= effective_bps and snr_ok:
            return k, inst_snr_db
    return 4, inst_snr_db


def simulate_packet_channel(
    packets: list[dict],
    config: ChannelConfig,
    burst_correlation: float = 0.35,
) -> list[SimulatedPacketTrace]:
    """Run real wire-sized packets through a physical token-bucket + unbiased Simple Gilbert loss channel."""
    effective_seed = config.seed if config.seed is not None else int(time.time_ns() & 0x7FFFFFFF)
    rng = random.Random(effective_seed)
    fhss_seed = config.seed if config.seed is not None else (effective_seed ^ 922)
    fhss = TaiwanFhssScheduler(seed=fhss_seed) if config.lora_enabled else None

    link_bps = max(config.bandwidth_kbps * 1000.0, 200.0)
    queue_free_at_ms = 0.0
    traces: list[SimulatedPacketTrace] = []

    # Unbiased two-state Simple Gilbert chain:
    # Given target loss p in [0, 1] and correlation b in [0, 1):
    #   P(Good -> Bad) = p * (1 - b)
    #   P(Bad -> Good) = (1 - p) * (1 - b)
    # Stationary probability P(Bad) = p exactly for all p in [0, 1].
    p = max(0.0, min(config.packet_loss_pct / 100.0, 1.0))
    b = max(0.0, min(burst_correlation, 0.9))
    p_good_to_bad = p * (1.0 - b)
    p_bad_to_good = (1.0 - p) * (1.0 - b)
    in_bad_state = (rng.random() < p) if p > 0.0 else False

    for idx, pkt in enumerate(packets):
        t_send_ms = float(pkt["t_send_ms"])
        wire_bytes = int(pkt["wire_bytes"])
        payload_bytes = int(pkt["payload_bytes"])
        rvq_layers = int(pkt.get("rvq_layers", 0))
        snr_db = float(pkt.get("simulated_snr_db", 10.0))

        lora_toa_ms = 0.0
        freq_mhz: float | None = None
        dwell_compliant = True
        phy_rejected = False

        if config.lora_enabled:
            if wire_bytes > CONFIG.sx1262_max_phy_payload_bytes:
                # Exceeds SX1262 hardware 255-byte PHY packet buffer
                phy_rejected = True
                dwell_compliant = False
                tx_duration_ms = config.max_queue_delay_ms + 1.0
            else:
                phys = compute_lora_physics(
                    sf=config.lora_sf,
                    bw_hz=config.lora_bw_hz,
                    cr_denom=config.lora_cr_denom,
                    payload_bytes=wire_bytes,
                )
                lora_toa_ms = phys.toa_ms
                tx_duration_ms = phys.toa_ms
                dwell_compliant = phys.lp0002_dwell_compliant
                freq_mhz = (
                    fhss.next_frequency_mhz()
                    if fhss and config.lora_bw_hz < CONFIG.lp0002_dts_min_bw_hz
                    else CONFIG.lp0002_band_start_mhz + 2.0
                )
        else:
            tx_duration_ms = (wire_bytes * 8.0 / link_bps) * 1000.0

        start_tx_ms = max(t_send_ms, queue_free_at_ms)
        queue_delay_ms = start_tx_ms - t_send_ms

        if phy_rejected or not dwell_compliant or (queue_delay_ms + tx_duration_ms > config.max_queue_delay_ms):
            status: PacketStatus = "dropped_congestion"
        else:
            queue_free_at_ms = start_tx_ms + tx_duration_ms

            if p <= 0.0:
                dropped = False
            elif p >= 1.0:
                dropped = True
            else:
                if idx > 0:
                    if in_bad_state:
                        if rng.random() < p_bad_to_good:
                            in_bad_state = False
                    else:
                        if rng.random() < p_good_to_bad:
                            in_bad_state = True
                dropped = in_bad_state

            status = "dropped_channel" if dropped else "delivered"

        traces.append(
            SimulatedPacketTrace(
                seq=int(pkt["seq"]),
                t_send_ms=round(t_send_ms, 1),
                payload_bytes=payload_bytes,
                wire_bytes=wire_bytes,
                rvq_layers=rvq_layers,
                status=status,
                queue_delay_ms=round(queue_delay_ms, 1),
                lora_toa_ms=round(lora_toa_ms, 2),
                fhss_freq_mhz=freq_mhz,
                simulated_snr_db=snr_db,
                dwell_compliant=dwell_compliant,
            )
        )

    return traces


def trace_to_dict(trace: SimulatedPacketTrace) -> dict:
    return asdict(trace)
