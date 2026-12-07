"""Run every prompting strategy on every paper pair and save the model outputs."""
import argparse
import datetime
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from llm import complete, model_name  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROMPTS = ROOT / "prompts"


def allowed_types():
    text = (PROMPTS / "conflict_types.txt").read_text()
    return re.findall(r"^- (\w+):", text, flags=re.M)


def parse_json(text):
    """Parse the model reply; tolerate code fences and extra text around the JSON."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            pass
    return None


def build_prompt(strategy, abstract_a, abstract_b):
    template = (PROMPTS / f"{strategy}.txt").read_text()
    types = (PROMPTS / "conflict_types.txt").read_text().strip()
    return (
        template.replace("{CONFLICT_TYPES}", types)
        .replace("{ABSTRACT_A}", abstract_a.strip())
        .replace("{ABSTRACT_B}", abstract_b.strip())
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", default="groq", choices=["groq", "ollama", "custom", "mock"])
    parser.add_argument("--model", help="override the provider's default model")
    parser.add_argument("--strategies", nargs="+", default=["zero_shot", "structured"])
    parser.add_argument("--pairs", nargs="+", help="e.g. pair1 pair3 (default: all)")
    parser.add_argument("--texts-dir", default=str(ROOT / "data" / "texts"))
    parser.add_argument("--out", default=str(ROOT / "outputs"))
    parser.add_argument("--delay", type=float, default=30,
                        help="seconds between calls (free tiers cap tokens per minute)")
    parser.add_argument("--force", action="store_true", help="overwrite existing outputs")
    args = parser.parse_args()

    name = model_name(args.provider, args.model)
    label = f"{args.provider}__{re.sub(r'[^A-Za-z0-9._-]+', '-', name)}"
    out_dir = pathlib.Path(args.out) / label
    out_dir.mkdir(parents=True, exist_ok=True)
    valid_types = allowed_types()

    gold_files = sorted((ROOT / "data" / "gold").glob("pair*.json"))
    if args.pairs:
        gold_files = [g for g in gold_files if g.stem in args.pairs]

    calls = 0
    for gold_file in gold_files:
        gold = json.loads(gold_file.read_text())
        pair_texts = pathlib.Path(args.texts_dir) / gold_file.stem
        try:
            abstract_a = (pair_texts / "paper_a.txt").read_text()
            abstract_b = (pair_texts / "paper_b.txt").read_text()
        except FileNotFoundError:
            sys.exit("Abstracts are missing. Run: python src/fetch_texts.py")

        for strategy in args.strategies:
            target = out_dir / f"{gold_file.stem}__{strategy}.json"
            if target.exists() and not args.force:
                print(f"skip {target.name} (exists; use --force to redo)")
                continue
            if calls and args.provider != "mock":
                time.sleep(args.delay)
            print(f"running {gold_file.stem} / {strategy} with {name}")
            prompt = build_prompt(strategy, abstract_a, abstract_b)
            raw, used_model = complete(args.provider, prompt, args.model)
            calls += 1
            parsed = parse_json(raw)
            record = {
                "pair_id": gold["pair_id"],
                "pair": gold_file.stem,
                "strategy": strategy,
                "provider": args.provider,
                "model": used_model,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "prompt": prompt,
                "raw_response": raw,
                "parsed": parsed,
                "valid_conflict_type": bool(parsed and parsed.get("conflict_type") in valid_types),
            }
            target.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
            if parsed is None:
                print("  WARNING: reply was not valid JSON (raw text saved)")

    print(f"done. outputs in {out_dir}")


if __name__ == "__main__":
    main()
