from __future__ import annotations

from typing import Dict, Any

from agentic_rag import generate_agentic_script


def generate_script(topic: str, subtopic: str) -> Dict[str, Any]:
    """
    Generates structured educational JSON script using Agentic RAG + Groq.
    """
    return generate_agentic_script(
        topic=topic,
        subtopic=subtopic
    )


if __name__ == "__main__":
    topic = input("Enter topic: ").strip()
    subtopic = input("Enter subtopic: ").strip()

    script = generate_script(topic, subtopic)

    import json
    from pathlib import Path

    # Create output folder
    output_dir = Path("outputs/json")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save JSON file
    output_file = output_dir / "test_script.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(script, f, indent=2, ensure_ascii=False)

    # Print in terminal
    print("\nGenerated Script:\n")
    print(json.dumps(script, indent=2, ensure_ascii=False))

    print(f"\nScript saved to: {output_file}")