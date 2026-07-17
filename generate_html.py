from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Dict, Any, List


def split_paragraphs(text: str) -> List[str]:
    """
    Splits narration into readable paragraphs.
    """
    text = str(text).strip()

    if not text:
        return []

    return [
        p.strip()
        for p in text.split("\n")
        if p.strip()
    ] or [text]


def generate_html_from_script(
    script: Dict[str, Any],
    output_path: str
):
    """
    Generates educational slide-style HTML from structured JSON script.
    """

    topic = escape(str(script.get("topic", "Educational Content")))
    subtopic = escape(str(script.get("subtopic", "Subtopic")))

    learning_objectives = script.get("learning_objectives", [])
    scenes = script.get("scenes", [])

    html_parts = []

    html_parts.append(f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>{topic} - {subtopic}</title>

<style>

body {{
    margin: 0;
    padding: 40px;
    background: #0f172a;
    font-family: Arial, sans-serif;
}}

.scene-card {{
    width: 1280px;
    height: 720px;

    margin: 40px auto;
    padding: 60px;

    box-sizing: border-box;

    background: linear-gradient(
        135deg,
        #1e293b,
        #0f172a
    );

    border-radius: 24px;

    color: white;

    position: relative;

    overflow: hidden;

    display: flex;
    flex-direction: column;
    justify-content: flex-start;
}}

.scene-number {{
    position: absolute;
    top: 30px;
    right: 40px;

    font-size: 22px;
    font-weight: bold;

    color: #38bdf8;
}}

.topic {{
    font-size: 24px;
    color: #38bdf8;

    margin-bottom: 10px;
}}

.slide-title {{
    font-size: 42px;
    font-weight: bold;

    line-height: 1.2;

    margin-bottom: 30px;

    color: #ffffff;
}}

.slide-content {{
    margin-top: 20px;
}}

.slide-content ul {{
    padding-left: 40px;
}}

.slide-content li {{
    font-size: 30px;
    line-height: 1.8;
    margin-bottom: 20px;
    color: #e2e8f0;
}}

.objectives {{
    margin-top: 20px;
}}

.objectives li {{
    font-size: 26px;
    margin-bottom: 18px;
}}

.footer {{
    position: absolute;
    bottom: 25px;
    left: 60px;

    font-size: 18px;

    color: #94a3b8;
}}

</style>
</head>

<body>
""")

    # Learning Objectives Slide 
    '''if learning_objectives:
        objectives_html = "".join(
            f"<li>{escape(str(obj))}</li>"
            for obj in learning_objectives
        )

        html_parts.append(f"""
<div class="scene-card">
    <div class="scene-number">Objectives</div>

    <div class="topic">{topic}</div>

    <div class="slide-title">
        Learning Objectives
    </div>

    <div class="objectives">
        <ul>
            {objectives_html}
        </ul>
    </div>

    <div class="footer">
        {subtopic}
    </div>
</div>
""") '''

    # Scene Slides
    for scene in scenes:
        scene_id = scene.get("scene_id", 0)

        slide_title = escape(
            str(scene.get("slide_title", "Untitled"))
        )

        slide_text = scene.get("slide_text", [])
        if not isinstance(slide_text, list):
            slide_text = []
        slide_points_html = "".join(
            f"<li>{escape(str(point))}</li>"
            for point in slide_text
        )


        html_parts.append(f"""
<div class="scene-card">

    <div class="scene-number">
        Scene {scene_id}
    </div>

    <div class="topic">
        {topic}
    </div>

    <div class="slide-title">
        {slide_title}
    </div>

    <div class="slide-content">
        <ul>
            {slide_points_html}
        </ul>
    </div>

    <div class="footer">
        {subtopic}
    </div>

</div>
""")

    html_parts.append("""
</body>
</html>
""")

    final_html = "\n".join(html_parts)

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        final_html,
        encoding="utf-8"
    )

    print(f"HTML generated successfully: {output_path}")


if __name__ == "__main__":
    import json

    json_path = input("Enter JSON script path: ").strip()

    output_html = input("Enter output HTML path: ").strip()

    with open(json_path, "r", encoding="utf-8") as f:
        script = json.load(f)

    generate_html_from_script(
        script=script,
        output_path=output_html
    )