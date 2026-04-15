# finalproj-sub

This folder is a cleaned mini-version of the useful `CVPR-T2I/` pipeline.

It keeps only the code needed to understand the jewelry augmentation flow:

1. generate motif combinations,
2. turn combinations into bracelet prompts,
3. optionally render bracelet images with Gemini,
4. optionally render ring images with Doubao.

It does not include the large generated output folders from `CVPR-T2I/`.

## Files

- `generate_combinations.py`
  Generates motif combinations JSON with `main_element`, `secondary_elements`, and `description`.

- `generate_bracelet_data.py`
  Main cleaned bracelet pipeline. It can:
  - generate English prompts from combinations,
  - optionally call Gemini image generation,
  - write prompts and image paths back into JSON.

- `generate_ring_data.py`
  Minimal ring-generation script using Doubao.

- `sample_element_combinations.json`
  Small sample input.

- `requirements.txt`
  Minimal dependencies.

## Minimal code summary

The original project is mostly data generation. The important logic is:

- combinations define semantic variation,
- prompt templates define visual constraints,
- different craft and material settings create augmentation variants,
- metadata stays in JSON and accumulates prompts plus output paths.

## Prompt pattern

The bracelet code uses the same structure repeatedly:

- object: bracelet
- background: pure white
- view: front view or perspective view
- material: gold or silver
- craft: `gufa`, `falang`, or `filigree`
- layout: one main motif plus optional secondary motifs
- rule: motifs must stay on the bracelet surface
- rule: keep a continuous circular bracelet shape

The original scripts often ask Gemini to rewrite a structured Chinese request into a polished English text-to-image prompt.

## Included bracelet prompt template

The cleaned bracelet script uses this Chinese request before Gemini rewrites it:

```text
我要使用文生图模型生成一个高质量的手镯。
请为我生成用于图像生成模型的英文 prompt。
要求：
- 视角：正视图或透视图
- 背景：纯白
- 材质：素金或素银
- 工艺：古法、珐琅或花丝
- 主要元素：{main_element}
- 次要元素：{secondary_elements}
- 排布：对称
- 所有意象都必须排布在手镯表面，不能破坏手镯原本的圆环形状

请只返回英文 prompt，不要解释。
```

For filigree, the script also injects texture keywords such as:

- `镂空花丝编织纹`
- `镂空花丝卷草纹`
- `镂空花丝缠枝纹`
- `镂空铜钱纹`
- `镂空海浪纹`

## Output schema

Each record stays close to the original project:

```json
{
  "id": 1,
  "main_element": "龙凤",
  "secondary_elements": ["祥云"],
  "description": "龙凤呈祥，祥云缭绕，寓意吉祥美满。",
  "prompt_gufa_gold": "...",
  "prompt_falang_silver": "...",
  "image_path_gufa_gold": "outputs/bracelets/bracelet_1_gufa_gold.png"
}
```

## Setup

```bash
cd finalproj-sub
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set API keys only if you want to call real models:

```bash
export GOOGLE_API_KEY=...
export ARK_API_KEY=...
export ARK_BASE_URL=...
```

## Example usage

Generate new motif combinations with Gemini:

```bash
python generate_combinations.py --output data/generated_combinations.json --count 20
```

Generate bracelet prompts only:

```bash
python generate_bracelet_data.py \
  --input sample_element_combinations.json \
  --output-json data/bracelet_prompts.json \
  --prompt-only
```

Generate bracelet prompts and images:

```bash
python generate_bracelet_data.py \
  --input sample_element_combinations.json \
  --output-json data/bracelet_outputs.json \
  --image-dir outputs/bracelets
```

Generate ring images with Doubao:

```bash
python generate_ring_data.py \
  --input sample_element_combinations.json \
  --output-json data/ring_outputs.json \
  --image-dir outputs/rings \
  --base-url ...
```

## Notes

- This mini-version removes hardcoded API keys and absolute filesystem paths from the original code.
- It keeps the core augmentation idea, not every experimental branch from `CVPR-T2I/`.
