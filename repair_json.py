from __future__ import annotations

import json
import re
from typing import Any, Dict


def extract_json_region(raw_text: str) -> str:
    """
    Extracts JSON content from raw LLM output.
    Handles:
    - ```json ... ```
    - extra explanation before/after JSON
    """
    if not raw_text:
        raise ValueError("Empty LLM output. Cannot extract JSON.")

    text = raw_text.strip()

    # Try extracting from markdown JSON code block
    code_block_match = re.search(
        r"```(?:json)?\s*(.*?)```",
        text,
        re.DOTALL | re.IGNORECASE,
    )

    if code_block_match:
        return code_block_match.group(1).strip()

    # Otherwise extract from first { to last }
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or start >= end:
        raise ValueError("No valid JSON object found in LLM output.")

    return text[start:end + 1].strip()


def normalize_json_text(json_text: str) -> str:
    """
    Fixes common JSON formatting issues.
    """
    text = json_text.strip()

    # Normalize smart quotes
    text = text.replace("“", '"').replace("”", '"')
    text = text.replace("‘", "'").replace("’", "'")

    # Remove trailing commas before } or ]
    text = re.sub(r",\s*}", "}", text)
    text = re.sub(r",\s*]", "]", text)

    # Remove invalid control characters
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)

    return text


def validate_script_schema(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ensures the script has the required structure.
    Adds safe defaults if minor fields are missing.
    """
    if not isinstance(data, dict):
        raise ValueError("Parsed JSON is not an object.")

    data.setdefault("topic", "Educational Content")
    data.setdefault("subtopic", "Subtopic")
    data.setdefault("learning_objectives", [])

    if "scenes" not in data or not isinstance(data["scenes"], list):
        raise ValueError("JSON must contain a 'scenes' list.")

    cleaned_scenes = []

    for index, scene in enumerate(data["scenes"], start=1):
        if not isinstance(scene, dict):
            continue

        slide_text = scene.get("slide_text", [])

        if not isinstance(slide_text, list):
            slide_text = []

        slide_text = [
            str(point).strip()
            for point in slide_text
            if str(point).strip()
        ]

        cleaned_scene = {
            "scene_id": int(scene.get("scene_id", index)),

            "slide_title": str(
                scene.get("slide_title", f"Scene {index}")
            ).strip(),

            "slide_text": slide_text,

            "narration": str(
                scene.get("narration", "")
            ).strip(),

            "diagram_type": str(
                scene.get("diagram_type", "none")
            ).strip(),

            "duration_seconds": int(
                scene.get("duration_seconds", 30)
            ),
        }

        if (
            cleaned_scene["slide_title"]
            and cleaned_scene["narration"]
        ):
            cleaned_scenes.append(cleaned_scene)

    if not cleaned_scenes:
        raise ValueError("No valid scenes found in JSON.")

    data["scenes"] = cleaned_scenes

    return data


def repair_raw_output_to_json(raw_text: str) -> Dict[str, Any]:
    """
    Main function:
    Raw LLM output → cleaned valid Python dictionary.
    """
    json_region = extract_json_region(raw_text)
    normalized = normalize_json_text(json_region)

    try:
        data = json.loads(normalized)

    except json.JSONDecodeError as e:
        raise ValueError(
            "JSON repair failed. The LLM output is still invalid.\n"
            f"Error: {e}\n\n"
            f"Cleaned text:\n{normalized}"
        )

    return validate_script_schema(data)


def save_repaired_json(
    raw_text: str,
    output_path: str,
) -> Dict[str, Any]:
    """
    Repairs raw output and saves it as a formatted JSON file.
    """
    data = repair_raw_output_to_json(raw_text)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return data


if __name__ == "__main__":
    raw_file = input(
        "Enter raw output file path: "
    ).strip()

    output_file = input(
        "Enter repaired JSON output path: "
    ).strip()

    with open(raw_file, "r", encoding="utf-8") as f:
        raw_text = f.read()

    repaired = save_repaired_json(
        raw_text,
        output_file,
    )

    print("JSON repaired successfully.")
    print(f"Saved to: {output_file}")