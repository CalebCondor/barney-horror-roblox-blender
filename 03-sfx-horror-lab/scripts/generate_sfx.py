import argparse
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

DEFAULT_PROMPT = (
    "Close-up brutal sound effect of a massive dinosaur biting and violently "
    "chewing raw meat and crushing thick bones, wet visceral crunching, heavy "
    "jaw snaps, dripping gore, low guttural throat rumble, dark cinematic "
    "horror foley, no music, no voiceover"
)
DEFAULT_DURATION = 5.0
DEFAULT_INFLUENCE = 0.45
DEFAULT_OUTPUT = "sfx_out/dinosaurio_masticando_carne_huesos.mp3"
DEFAULT_HORROR_OUTPUT = "output/dinosaurio_masticando_tetrico.wav"
DEFAULT_PITCH = -2.5

ELEVENLABS_SFX_URL = (
    "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"
)


def resolve_path(project_root: Path, raw_path: str) -> Path:
    path = Path(raw_path)
    return path if path.is_absolute() else project_root / path


def apply_horror_fx(input_path: Path, output_path: Path, pitch_semitones: float) -> float:
    from pedalboard import (
        Distortion,
        HighShelfFilter,
        Limiter,
        LowShelfFilter,
        Pedalboard,
        PitchShift,
        Reverb,
    )
    from pedalboard.io import AudioFile

    output_path.parent.mkdir(parents=True, exist_ok=True)

    board = Pedalboard(
        [
            PitchShift(semitones=pitch_semitones),
            LowShelfFilter(cutoff_frequency_hz=120.0, gain_db=6.0),
            HighShelfFilter(cutoff_frequency_hz=6500.0, gain_db=-3.0),
            Distortion(drive_db=3.5),
            Reverb(
                room_size=0.72,
                damping=0.65,
                wet_level=0.28,
                dry_level=0.82,
            ),
            Limiter(threshold_db=-1.0),
        ]
    )

    with AudioFile(str(input_path)) as reader:
        audio = reader.read(reader.frames)
        samplerate = reader.samplerate
        num_channels = reader.num_channels

    processed = board(audio, samplerate)

    with AudioFile(str(output_path), "w", samplerate, num_channels) as writer:
        writer.write(processed)

    return processed.shape[1] / float(samplerate)


def main() -> int:
    project_root = Path(__file__).resolve().parent.parent
    env_path = project_root / ".env"
    load_dotenv(dotenv_path=env_path)

    parser = argparse.ArgumentParser(
        description="Genera efectos de sonido via ElevenLabs Sound Effects API."
    )
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Prompt en ingles para el SFX.")
    parser.add_argument(
        "--duration",
        type=float,
        default=DEFAULT_DURATION,
        help="Duracion aproximada en segundos (0.5 a 22.0).",
    )
    parser.add_argument(
        "--influence",
        type=float,
        default=DEFAULT_INFLUENCE,
        help="Prompt influence (0.0 a 1.0).",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="Ruta de salida del SFX original (.mp3).",
    )
    parser.add_argument(
        "--horror-output",
        default=DEFAULT_HORROR_OUTPUT,
        help="Ruta de salida de la version tetrica procesada (.wav).",
    )
    parser.add_argument(
        "--pitch",
        type=float,
        default=DEFAULT_PITCH,
        help="Cambio de tono en semitonos para la version tetrica.",
    )
    parser.add_argument(
        "--no-horror",
        action="store_true",
        help="Omite la generacion de la version tetrica con pedalboard.",
    )
    args = parser.parse_args()

    api_key = os.getenv("AI_API_KEY", "").strip()
    if not api_key:
        print(
            f"ERROR: AI_API_KEY no esta configurada o esta vacia en {env_path}. "
            "Agrega tu clave de ElevenLabs en AI_API_KEY=... y vuelve a ejecutar el script.",
            file=sys.stderr,
        )
        return 1

    if not (0.5 <= args.duration <= 22.0):
        print(
            f"ERROR: --duration debe estar entre 0.5 y 22.0 segundos (recibido: {args.duration}).",
            file=sys.stderr,
        )
        return 1

    if not (0.0 <= args.influence <= 1.0):
        print(
            f"ERROR: --influence debe estar entre 0.0 y 1.0 (recibido: {args.influence}).",
            file=sys.stderr,
        )
        return 1

    output_path = resolve_path(project_root, args.output)
    horror_output_path = resolve_path(project_root, args.horror_output)

    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": args.prompt,
        "duration_seconds": args.duration,
        "prompt_influence": args.influence,
    }

    print(f"Solicitando SFX a ElevenLabs ({args.duration:.1f}s)...")
    try:
        response = requests.post(
            ELEVENLABS_SFX_URL,
            headers=headers,
            json=payload,
            timeout=90,
        )
    except requests.RequestException as exc:
        print(f"ERROR de red al llamar a ElevenLabs: {exc}", file=sys.stderr)
        return 1

    if response.status_code != 200:
        print(
            f"ERROR ElevenLabs HTTP {response.status_code}: {response.text}",
            file=sys.stderr,
        )
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)
    size_kb = len(response.content) / 1024.0
    print(f"OK SFX original guardado en: {output_path} ({size_kb:.1f} KB)")

    if not args.no_horror:
        print(f"Aplicando efectos tetricos con pedalboard (pitch={args.pitch} st)...")
        try:
            duration_sec = apply_horror_fx(output_path, horror_output_path, args.pitch)
        except Exception as exc:
            print(
                f"ERROR al procesar la version tetrica con pedalboard: {exc}",
                file=sys.stderr,
            )
            return 1
        print(
            f"OK SFX tetrico guardado en: {horror_output_path} "
            f"({duration_sec:.2f}s)"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
