#!/usr/bin/env python3
"""Generate bracelet prompts and optional images from motif combinations."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Iterable

from google import genai


CRAFT_SPECS = {
    "gufa_gold": {"material": "素金", "craft": "古法", "texture": None},
    "gufa_silver": {"material": "素银", "craft": "古法", "texture": None},
    "falang_gold": {"material": "素金", "craft": "珐琅", "texture": None},
    "falang_silver": {"material": "素银", "craft": "珐琅", "texture": None},
    "filigree_gold": {"material": "素金", "craft": "花丝", "texture": "镂空花丝编织纹"},
    "filigree_silver": {"material": "素银", "craft": "花丝", "texture": "镂空花丝编织纹"},
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def build_prompt_request(
    *,
    main_element: str,
    secondary_elements: Iterable[str],
    material: str,
    craft: str,
    view: str,
    texture: str | None,
) -> str:
    secondary_text = "、".join(secondary_elements) if secondary_elements else "无次要元素"
    texture_line = f"- 底纹：{texture}\n" if texture else ""
    return f"""
我要使用文生图模型生成一个高质量的手镯。请为我生成用于图像生成模型的英文 prompt。

要求：
- 视角：{view}
- 背景：纯白
- 材质：{material}
- 工艺：{craft}
{texture_line}- 主要元素：{main_element}
- 次要元素：{secondary_text}
- 排布：对称
- 所有意象必须排布在手镯表面
- 不要破坏手镯原本连续的圆环形状
- 风格：高质量产品图，不要宝石，不要复杂背景

请只返回英文 prompt，不要解释。
""".strip()


def generate_english_prompt(client: genai.Client, request_text: str, model: str) -> str:
    response = client.models.generate_content(model=model, contents=[request_text])
    return response.candidates[0].content.parts[0].text.strip()


def generate_image(client: genai.Client, prompt: str, model: str, output_path: Path) -> bool:
    response = client.models.generate_content(model=model, contents=[prompt])
    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(part.inline_data.data)
            return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--image-dir", type=Path, default=Path("outputs/bracelets"))
    parser.add_argument("--prompt-model", default="gemini-2.5-flash")
    parser.add_argument("--image-model", default="gemini-2.5-flash-image-preview")
    parser.add_argument("--crafts", nargs="+", default=["gufa_gold", "falang_silver"])
    parser.add_argument("--view", default="正视图", choices=["正视图", "透视图"])
    parser.add_argument("--prompt-only", action="store_true")
    args = parser.parse_args()

    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise SystemExit("GOOGLE_API_KEY is required.")

    client = genai.Client(api_key=api_key)
    data = load_json(args.input)
    combinations = data.get("combinations", [])

    for combo in combinations:
        combo_id = combo["id"]
        main_element = combo["main_element"]
        secondary_elements = combo.get("secondary_elements", [])

        for craft_key in args.crafts:
            if craft_key not in CRAFT_SPECS:
                raise SystemExit(f"Unknown craft setting: {craft_key}")

            spec = CRAFT_SPECS[craft_key]
            prompt_field = f"prompt_{craft_key}"
            image_field = f"image_path_{craft_key}"

            if not combo.get(prompt_field):
                request_text = build_prompt_request(
                    main_element=main_element,
                    secondary_elements=secondary_elements,
                    material=spec["material"],
                    craft=spec["craft"],
                    view=args.view,
                    texture=spec["texture"],
                )
                combo[prompt_field] = generate_english_prompt(client, request_text, args.prompt_model)

            if args.prompt_only:
                continue

            image_name = f"bracelet_{combo_id}_{craft_key}.png"
            output_path = args.image_dir / image_name
            ok = generate_image(client, combo[prompt_field], args.image_model, output_path)
            if ok:
                combo[image_field] = str(output_path)

    save_json(args.output_json, data)
    print(f"Saved updated bracelet metadata to {args.output_json}")


if __name__ == "__main__":
    main()
