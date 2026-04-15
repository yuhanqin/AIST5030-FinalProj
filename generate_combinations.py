#!/usr/bin/env python3
"""Generate jewelry motif combinations with Gemini."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from google import genai


MAIN_ELEMENTS = [
    "龙凤",
    "龙",
    "凤",
    "牡丹花",
    "高山",
    "花卉",
    "葫芦",
]

SECONDARY_ELEMENTS = [
    "火焰珠",
    "祥云",
    "花卉",
    "荷叶",
    "莲花",
    "荷花",
    "莲蓬",
    "梅花",
    "铜钱",
]


def build_request(count: int) -> str:
    return f"""
你是一位中国传统艺术专家。请根据下列元素，生成 {count} 组适合首饰设计的数据增强组合。

主要元素（每组必须且只能有 1 个）：
{", ".join(MAIN_ELEMENTS)}

次要元素（每组可以有 0-2 个）：
{", ".join(SECONDARY_ELEMENTS)}

要求：
1. 搭配符合中国传统美学。
2. 组合适合用于手镯或戒指纹样设计。
3. 避免明显冲突或不协调的组合。
4. 尽量多样。

请返回 JSON，格式如下：
{{
  "combinations": [
    {{
      "id": 1,
      "main_element": "龙",
      "secondary_elements": ["祥云"],
      "description": "飞龙在天，祥云缭绕，寓意吉庆升腾。"
    }}
  ]
}}
""".strip()


def parse_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned.replace("```json", "", 1).replace("```", "").strip()
    return json.loads(cleaned)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=20)
    parser.add_argument("--model", default="gemini-2.5-flash")
    args = parser.parse_args()

    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise SystemExit("GOOGLE_API_KEY is required.")

    client = genai.Client(api_key=api_key)
    request_text = build_request(args.count)
    response = client.models.generate_content(model=args.model, contents=[request_text])
    raw_text = response.candidates[0].content.parts[0].text
    data = parse_json(raw_text)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(data.get('combinations', []))} combinations to {args.output}")


if __name__ == "__main__":
    main()
