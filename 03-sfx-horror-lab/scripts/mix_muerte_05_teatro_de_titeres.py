from pathlib import Path

import numpy as np
from pedalboard import (
    Distortion,
    Limiter,
    LowpassFilter,
    LowShelfFilter,
    Pedalboard,
    Reverb,
)
from pedalboard.io import AudioFile

SAMPLE_RATE = 44100
CHANNELS = 2
TOTAL_DURATION_S = 3.60
TOTAL_SAMPLES = int(round(TOTAL_DURATION_S * SAMPLE_RATE))

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STEMS_DIR = PROJECT_ROOT / "sfx_out" / "muerte_05_teatro_de_titeres" / "capas"
OUT_DIR = PROJECT_ROOT / "output" / "muerte_05_teatro_de_titeres"


def db_to_gain(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def load_stereo(path: Path, target_sr: int = SAMPLE_RATE) -> np.ndarray:
    with AudioFile(str(path)) as reader:
        if reader.samplerate != target_sr:
            with reader.resampled_to(target_sr) as resampled:
                audio = resampled.read(resampled.frames).astype(np.float32)
        else:
            audio = reader.read(reader.frames).astype(np.float32)
    if audio.shape[0] == 1:
        audio = np.repeat(audio, 2, axis=0)
    elif audio.shape[0] > 2:
        audio = audio[:2, :]
    return audio


def trim_with_fades(
    audio: np.ndarray,
    max_samples: int,
    fade_in_ms: float = 5.0,
    fade_out_ms: float = 25.0,
) -> np.ndarray:
    clip = audio[:, :max_samples].copy()
    n = clip.shape[1]
    if n == 0:
        return clip
    fi = min(int(SAMPLE_RATE * fade_in_ms / 1000.0), n // 2)
    fo = min(int(SAMPLE_RATE * fade_out_ms / 1000.0), n // 2)
    if fi > 0:
        clip[:, :fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[None, :]
    if fo > 0:
        clip[:, -fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[None, :]
    return clip


def apply_gain_ramp(audio: np.ndarray, start_gain: float, end_gain: float) -> np.ndarray:
    n = audio.shape[1]
    if n == 0:
        return audio
    ramp = np.linspace(start_gain, end_gain, n, dtype=np.float32)[None, :]
    return audio * ramp


def place_clip(mix: np.ndarray, clip: np.ndarray, start_s: float) -> None:
    start = int(round(start_s * SAMPLE_RATE))
    if start >= mix.shape[1]:
        return
    avail = min(clip.shape[1], mix.shape[1] - start)
    mix[:, start : start + avail] += clip[:, :avail]


def normalize_peak(audio: np.ndarray, target_db: float = -1.0) -> np.ndarray:
    peak = float(np.max(np.abs(audio)))
    if peak > 1e-6:
        audio = audio * (db_to_gain(target_db) / peak)
    return audio


def build_mix(take: int) -> tuple[np.ndarray, np.ndarray]:
    suffix = f"t{take:02d}.mp3"

    def stem(name: str) -> np.ndarray:
        p = STEMS_DIR / f"{name}_{suffix}"
        if not p.exists():
            p = STEMS_DIR / f"{name}_t01.mp3"
        return normalize_peak(load_stereo(p), target_db=-3.0)

    tentacles = stem("01_tentaculos_atadura")
    claps = stem("02_aplausos_teatro")
    steps = stem("03_pasos_pesados")
    crack = stem("04_quiebre_seco")
    thud = stem("05_caida_piso")

    mix = np.zeros((CHANNELS, TOTAL_SAMPLES), dtype=np.float32)

    # 0.00s - 1.18s: Wet tentacles wrapping tightly around limbs (close-mic, +1 dB, 30ms fade-out)
    t_clip = trim_with_fades(tentacles, int(1.18 * SAMPLE_RATE), fade_in_ms=5.0, fade_out_ms=30.0)
    place_clip(mix, t_clip * db_to_gain(1.0), 0.00)

    # 0.15s - 1.30s: Slow hollow clapping in empty theater (0 dB, hard cut with 25ms fade-out at 1.30s)
    c_clip = trim_with_fades(claps, int(1.15 * SAMPLE_RATE), fade_in_ms=8.0, fade_out_ms=25.0)
    place_clip(mix, c_clip * db_to_gain(0.0), 0.15)

    # 1.32s - 2.15s: Two slow heavy footsteps approaching (0.55 -> 1.15 ramp, 20ms fade-out)
    s_in = trim_with_fades(steps, int(0.83 * SAMPLE_RATE), fade_in_ms=8.0, fade_out_ms=20.0)
    s_in = apply_gain_ramp(s_in, 0.55, 1.15)
    place_clip(mix, s_in, 1.32)

    # 2.15s - 2.45s: Exact 0.30s tense dead silence with ultra-subtle -38 dB 52 Hz sub-hum
    hum_start = int(round(2.15 * SAMPLE_RATE))
    hum_len = int(round(0.30 * SAMPLE_RATE))
    t = np.arange(hum_len, dtype=np.float32) / float(SAMPLE_RATE)
    hum = (np.sin(2.0 * np.pi * 52.0 * t) * db_to_gain(-38.0)).astype(np.float32)
    env = np.ones(hum_len, dtype=np.float32)
    edge = min(int(0.015 * SAMPLE_RATE), hum_len // 4)
    env[:edge] = np.linspace(0.0, 1.0, edge, dtype=np.float32)
    env[-edge:] = np.linspace(1.0, 0.0, edge, dtype=np.float32)
    mix[:, hum_start : hum_start + hum_len] += (hum * env)[None, :]

    # 2.45s - 2.85s: Razor-sharp dry snap crack (+2.5 dB)
    k_clip = trim_with_fades(crack, int(0.40 * SAMPLE_RATE), fade_in_ms=2.0, fade_out_ms=20.0)
    place_clip(mix, k_clip * db_to_gain(2.5), 2.45)

    # 2.68s - 3.30s: Heavy limp body thud on concrete (+1 dB)
    d_clip = trim_with_fades(thud, int(0.62 * SAMPLE_RATE), fade_in_ms=3.0, fade_out_ms=35.0)
    place_clip(mix, d_clip * db_to_gain(1.0), 2.68)

    # 2.90s - 3.56s: Calm receding footsteps (low-pass filtered, 0.45 -> 0.12 ramp, clean tail to 3.60s)
    lp_board = Pedalboard([LowpassFilter(cutoff_frequency_hz=1400.0)])
    s_out = lp_board(steps, SAMPLE_RATE)
    s_out = trim_with_fades(s_out, int(0.66 * SAMPLE_RATE), fade_in_ms=10.0, fade_out_ms=40.0)
    s_out = apply_gain_ramp(s_out, 0.45, 0.12)
    place_clip(mix, s_out, 2.90)

    # Final 40ms safety fade-out at 3.60s
    tail = int(0.040 * SAMPLE_RATE)
    mix[:, -tail:] *= np.linspace(1.0, 0.0, tail, dtype=np.float32)[None, :]

    clean_limiter = Pedalboard([Limiter(threshold_db=-0.5)])
    clean_mix = clean_limiter(mix, SAMPLE_RATE)

    dark_master_board = Pedalboard(
        [
            LowShelfFilter(cutoff_frequency_hz=100.0, gain_db=4.0),
            Distortion(drive_db=2.0),
            Reverb(room_size=0.65, damping=0.60, wet_level=0.16, dry_level=0.90),
            Limiter(threshold_db=-0.5),
        ]
    )
    dark_mix = dark_master_board(mix, SAMPLE_RATE)
    return clean_mix, dark_mix


def save_wav(path: Path, audio: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with AudioFile(str(path), "w", SAMPLE_RATE, CHANNELS) as writer:
        writer.write(audio)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for take in (1, 2):
        clean_mix, dark_mix = build_mix(take)
        clean_path = OUT_DIR / f"muerte_05_teatro_mix_v{take}.wav"
        dark_path = OUT_DIR / f"muerte_05_teatro_tetrico_v{take}.wav"
        save_wav(clean_path, clean_mix)
        save_wav(dark_path, dark_mix)
        dur = clean_mix.shape[1] / float(SAMPLE_RATE)
        print(
            f"OK v{take} | clean={clean_path.name} ({clean_path.stat().st_size}B) | "
            f"tetrico={dark_path.name} ({dark_path.stat().st_size}B) | {dur:.2f}s"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
