from __future__ import annotations

import json
from pathlib import Path

from generate_script import generate_script
from repair_json import validate_script_schema
from generate_html import generate_html_from_script
from generate_snapshots import capture_snapshots_from_html
from generate_audio import generate_scene_audios
from compile_video import compile_video_from_scenes


def safe_name(name: str) -> str:
    return "".join(
        c if c.isalnum() or c in ("_", "-") else "_"
        for c in name
    ).strip("_").lower()


def run_pipeline(topic: str, subtopic: str):
    tag = safe_name(subtopic)

    output_dir = Path("outputs")

    json_dir = output_dir / "json"
    html_dir = output_dir / "html"
    frames_dir = output_dir / "frames" / tag
    audio_dir = output_dir / "audio" / tag
    video_dir = output_dir / "videos"

    json_dir.mkdir(parents=True, exist_ok=True)
    html_dir.mkdir(parents=True, exist_ok=True)
    video_dir.mkdir(parents=True, exist_ok=True)

    json_path = json_dir / f"script_{tag}.json"
    html_path = html_dir / f"{tag}.html"
    video_path = video_dir / f"{tag}_video.mp4"

    print("Step 1: Generating script using Agentic RAG...")
    script = generate_script(topic, subtopic)

    print("Step 2: Validating JSON...")
    script = validate_script_schema(script)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(script, f, indent=2, ensure_ascii=False)

    print(f"JSON saved: {json_path}")

    print("Step 3: Generating HTML...")
    generate_html_from_script(
        script=script,
        output_path=str(html_path)
    )

    print("Step 4: Capturing slide snapshots...")
    frame_paths = capture_snapshots_from_html(
        html_file=str(html_path),
        output_dir=str(frames_dir),
    )

    print("Step 5: Generating narration audio...")
    audio_paths = generate_scene_audios(
        script=script,
        output_dir=str(audio_dir),
    )

    print("Step 6: Compiling final video...")
    final_video = compile_video_from_scenes(
        frame_paths=frame_paths,
        audio_paths=audio_paths,
        output_video=str(video_path),
    )

    print("\nPipeline completed successfully.")
    print(f"Final video saved at: {final_video}")


if __name__ == "__main__":
    topic = input("Enter topic: ").strip()
    subtopic = input("Enter subtopic: ").strip()

    run_pipeline(topic, subtopic)