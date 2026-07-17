from __future__ import annotations

import shutil
from pathlib import Path
from typing import List

from playwright.sync_api import sync_playwright


def clean_output_dir(output_dir: str):
    out_dir = Path(output_dir)

    out_dir.mkdir(parents=True, exist_ok=True)

    for item in out_dir.iterdir():
        try:
            if item.is_file():
                item.unlink()
        except Exception as e:
            print(f"Could not delete {item}: {e}")


def capture_snapshots_from_html(
    html_file: str,
    output_dir: str = "outputs/frames",
    card_selector: str = ".scene-card",
    page_width: int = 1400,
    page_height: int = 900,
) -> List[str]:

    html_path = Path(html_file).resolve()

    if not html_path.exists():
        raise FileNotFoundError(f"HTML file not found: {html_path}")

    clean_output_dir(output_dir)
    out_dir = Path(output_dir)

    frame_paths: List[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={"width": page_width, "height": page_height},
            device_scale_factor=1,
        )

        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_timeout(1000)

        cards = page.locator(card_selector)
        count = cards.count()

        if count == 0:
            browser.close()
            raise ValueError(f"No elements found using selector: {card_selector}")

        print(f"Found {count} scene cards.")

        for index in range(count):
            output_path = out_dir / f"frame_{index + 1:03d}.png"

            cards.nth(index).screenshot(path=str(output_path))

            frame_paths.append(str(output_path))
            print(f"Saved frame: {output_path}")

        browser.close()

    return frame_paths


if __name__ == "__main__":
    html_file = input("Enter HTML file path: ").strip()
    output_dir = input("Enter output frames folder: ").strip()

    if not output_dir:
        output_dir = "outputs/frames/test"

    capture_snapshots_from_html(
        html_file=html_file,
        output_dir=output_dir,
    )

    print("Snapshot generation completed.")