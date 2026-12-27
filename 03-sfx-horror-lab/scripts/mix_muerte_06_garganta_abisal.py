from pathlib import Path

import numpy as np
from pedalboard import (
    Distortion,
    Limiter,
    LowShelfFilter,
    Pedalboard,
    Reverb,
)
from pedalboard.io import AudioFile

SAMPLE_RATE = 44100
CHANNELS = 2
TOTAL_DURATION_S = 3.30
TOTAL_SAMPLES = int(round(TOTAL_DURATION_S * SAMPLE_RATE))

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STEMS_DIR = PROJECT_ROOT / "sfx_out" / "muerte_06_garganta_abisal" / "capas"
OUT_DIR = PROJECT_ROOT / "output" / "muerte_06_garganta_abisal"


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


def normalize_peak(audio: np.ndarray, target_db: float = -3.0) -> np.ndarray:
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

    stalk = stem("01_caida_y_acecho")
    jaw_rumble = stem("02_mandibula_y_grunido")
    slime_drops = stem("03_gotas_viscosas")
    gulp = stem("04_engullido_tentaculos")
    vhs_close = stem("05_cierre_estatica_vhs")

    mix = np.zeros((CHANNELS, TOTAL_SAMPLES), dtype=np.float32)

    # 0.00s - 0.95s: Monster drops on all fours inside vent / above player (0 dB, 30ms fade-out)
    c1 = trim_with_fades(stalk, int(0.95 * SAMPLE_RATE), fade_in_ms=5.0, fade_out_ms=30.0)
    place_clip(mix, c1 * db_to_gain(0.0), 0.00)

    # 0.85s - 2.25s: Head lowering + stretching jaw + cavernous throat rumble (0.60 -> 1.15 ramp)
    c2 = trim_with_fades(jaw_rumble, int(1.40 * SAMPLE_RATE), fade_in_ms=10.0, fade_out_ms=30.0)
    c2 = apply_gain_ramp(c2, 0.60, 1.15)
    place_clip(mix, c2, 0.85)

    # 1.05s - 2.15s: Thick viscous slime drops hitting lens (-3.5 dB, 25ms fade-out)
    c3 = trim_with_fades(slime_drops, int(1.10 * SAMPLE_RATE), fade_in_ms=6.0, fade_out_ms=25.0)
    place_clip(mix, c3 * db_to_gain(-3.5), 1.05)

    # 2.15s - 2.92s: Cavernous swallowing gulp + tentacles closing around mic (+1.5 dB)
    c4 = trim_with_fades(gulp, int(0.77 * SAMPLE_RATE), fade_in_ms=5.0, fade_out_ms=25.0)
    place_clip(mix, c4 * db_to_gain(1.5), 2.15)

    # 2.88s - 3.30s: Heavy muffled close + harsh VHS static burst (+1.0 dB, crisp 20ms tail fade)
    c5 = trim_with_fades(vhs_close, int(0.42 * SAMPLE_RATE), fade_in_ms=2.0, fade_out_ms=20.0)
    place_clip(mix, c5 * db_to_gain(1.0), 2.88)

    # Final 20ms safety fade-out at 3.30s
    tail = int(0.020 * SAMPLE_RATE)
    mix[:, -tail:] *= np.linspace(1.0, 0.0, tail, dtype=np.float32)[None, :]

    clean_limiter = Pedalboard([Limiter(threshold_db=-0.5)])
    clean_mix = clean_limiter(mix, SAMPLE_RATE)

    dark_master_board = Pedalboard(
        [
            LowShelfFilter(cutoff_frequency_hz=95.0, gain_db=5.0),
            Distortion(drive_db=2.5),
            Reverb(room_size=0.52, damping=0.72, wet_level=0.18, dry_level=0.88),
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
        clean_path = OUT_DIR / f"muerte_06_garganta_mix_v{take}.wav"
        dark_path = OUT_DIR / f"muerte_06_garganta_tetrico_v{take}.wav"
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
