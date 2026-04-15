#!/usr/bin/env python3
"""Generate ring images with Doubao from motif combinations."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import requests
from PIL import Image

try:
    from volcenginesdkarkruntime import Ark
except ImportError as exc:
    raise SystemExit(
        "volcengine-python-sdk is required for ring generation."
    ) from exc


TEXTURES = ["花丝编织", "花丝卷草", "花丝缠枝", "铜钱", "海浪"]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def build_ring_prompt(main_element: str, secondary_elements: list[str], texture: str) -> str:
    secondary_text = "、".join(secondary_elements) if secondary_elements else "无次要元素"
    return f"镂空{texture}{main_element}纹素银戒指，辅以{secondary_text}元素，纯白背景，产品图"


def download_image(url: str, output_path: Path) -> None:
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.open(response.raw).convert("RGB")
    image.save(output_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--image-dir", type=Path, default=Path("outputs/rings"))
    parser.add_argument("--model", default="doubao-seedream-4-0-250828")
    parser.add_argument("--texture", default="花丝编织", choices=TEXTURES)
    parser.add_argument("--base-url", default=os.environ.get("ARK_BASE_URL"))
    args = parser.parse_args()

    api_key = os.environ.get("ARK_API_KEY")
    if not api_key:
        raise SystemExit("ARK_API_KEY is required.")
    if not args.base_url:
        raise SystemExit("ARK_BASE_URL or --base-url is required.")

    client = Ark(base_url=args.base_url, api_key=api_key)
    data = load_json(args.input)
    results = []

    for combo in data.get("combinations", []):
        combo_id = combo["id"]
        prompt = build_ring_prompt(
            combo["main_element"],
            combo.get("secondary_elements", []),
            args.texture,
        )
        response = client.images.generate(model=args.model, prompt=prompt, watermark=False)
        image_url = response.data[0].url
        output_path = args.image_dir / f"ring_{combo_id}_{args.texture}.png"
        download_image(image_url, output_path)
        results.append(
            {
                "id": combo_id,
                "prompt": prompt,
                "texture": args.texture,
                "image_path": str(output_path),
            }
        )

    save_json(args.output_json, {"results": results})
    print(f"Saved ring metadata to {args.output_json}")


if __name__ == "__main__":
    main()
