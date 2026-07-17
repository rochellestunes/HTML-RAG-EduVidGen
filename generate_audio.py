from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Dict, Any, List

import edge_tts


VOICE = "en-IN-PrabhatNeural"


def clean_output_dir(output_dir: str):
    out_dir = Path(output_dir)

    out_dir.mkdir(parents=True, exist_ok=True)

    for item in out_dir.iterdir():
        try:
            if item.is_file():
                item.unlink()
        except Exception as e:
            print(f"Could not delete {item}: {e}")


def safe_filename(name: str) -> str:
    return "".join(
        c if c.isalnum() or c in ("_", "-") else "_"
        for c in name
    ).strip("_")


def build_scene_text(scene: Dict[str, Any]) -> str:
    title = str(scene.get("slide_title", "")).strip()
    narration = str(scene.get("narration", "")).strip()

    if title and narration:
        return f"{title}. {narration}"

    if narration:
        return narration

    return title


async def generate_audio_async(
    text: str,
    output_file: str,
    voice: str = VOICE,
):
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
    )

    await communicate.save(output_file)


def generate_audio(
    text: str,
    output_file: str,
    voice: str = VOICE,
):
    asyncio.run(
        generate_audio_async(
            text=text,
            output_file=output_file,
            voice=voice,
        )
    )


def generate_scene_audios(
    script: Dict[str, Any],
    output_dir: str = "outputs/audio",
    voice: str = VOICE,
) -> List[str]:

    clean_output_dir(output_dir)
    out_dir = Path(output_dir)

    scenes = script.get("scenes", [])

    if not scenes:
        raise ValueError("No scenes found in script.")

    audio_paths: List[str] = []

    for scene in scenes:
        scene_id = int(scene.get("scene_id", len(audio_paths) + 1))
        title = str(scene.get("slide_title", f"scene_{scene_id}"))

        filename = f"scene_{scene_id:03d}_{safe_filename(title)}.mp3"
        output_file = out_dir / filename

        text = build_scene_text(scene)

        if not text.strip():
            print(f"Skipping scene {scene_id}: empty narration.")
            continue

        print(f"Generating audio for Scene {scene_id}: {title}")

        generate_audio(
            text=text,
            output_file=str(output_file),
            voice=voice,
        )

        audio_paths.append(str(output_file))
        print(f"Saved audio: {output_file}")

    return audio_paths


if __name__ == "__main__":
    import json

    json_path = input("Enter JSON script path: ").strip()
    output_dir = input("Enter output audio folder: ").strip()

    if not output_dir:
        output_dir = "outputs/audio/test"

    with open(json_path, "r", encoding="utf-8") as f:
        script = json.load(f)

    generate_scene_audios(
        script=script,
        output_dir=output_dir,
    )

    print("Audio generation completed.")