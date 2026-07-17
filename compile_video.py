from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List


def compile_video_from_scenes(
    frame_paths: List[str],
    audio_paths: List[str],
    output_video: str = "outputs/videos/final_video.mp4",
    width: int = 1280,
    height: int = 720,
):
    if len(frame_paths) != len(audio_paths):
        raise ValueError(
            f"Frame count and audio count do not match. "
            f"Frames: {len(frame_paths)}, Audio: {len(audio_paths)}"
        )

    output_path = Path(output_video)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    import shutil
    temp_dir = output_path.parent / "temp_clips"
    # Remove old temp clips
    if temp_dir.exists():
        for item in temp_dir.iterdir():
            try:
                if item.is_file():
                    item.unlink()
            except Exception as e:
                print(f"Could not delete {item}: {e}")
    temp_dir.mkdir(parents=True, exist_ok=True)

    clip_paths = []

    for index, (frame, audio) in enumerate(zip(frame_paths, audio_paths), start=1):
        frame_path = Path(frame)
        audio_path = Path(audio)

        if not frame_path.exists():
            raise FileNotFoundError(f"Frame not found: {frame_path}")

        if not audio_path.exists():
            raise FileNotFoundError(f"Audio not found: {audio_path}")

        clip_path = temp_dir / f"clip_{index:03d}.mp4"

        cmd = [
            "ffmpeg",
            "-y",
            "-loop", "1",
            "-i", str(frame_path),
            "-i", str(audio_path),
            "-vf",
            f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,"
            "format=yuv420p",
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(clip_path),
        ]

        print(f"Creating video clip {index}...")
        subprocess.run(cmd, check=True)

        clip_paths.append(clip_path)

    concat_file = temp_dir / "concat_list.txt"

    with open(concat_file, "w", encoding="utf-8") as f:
        for clip in clip_paths:
            f.write(f"file '{clip.resolve().as_posix()}'\n")

    merge_cmd = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(output_path),
    ]

    print("Merging all scene clips...")
    subprocess.run(merge_cmd, check=True)

    print(f"Final video generated: {output_path}")

    return str(output_path)


if __name__ == "__main__":
    frames_folder = Path(input("Enter frames folder: ").strip())
    audio_folder = Path(input("Enter audio folder: ").strip())
    output_video = input("Enter output video path: ").strip()

    if not output_video:
        output_video = "outputs/videos/test_video.mp4"

    frame_paths = sorted(
        str(p) for p in frames_folder.glob("*.png")
    )

    audio_paths = sorted(
        str(p) for p in audio_folder.glob("*.mp3")
    )

    compile_video_from_scenes(
        frame_paths=frame_paths,
        audio_paths=audio_paths,
        output_video=output_video,
    )