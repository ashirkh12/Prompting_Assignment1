"""Compare model outputs with the gold labels.

Writes, next to the outputs of one run:
  results/manual_scores.csv  template for your manual scores (created once)
  results/results.csv        table with automatic and manual columns
  results/results_table.md   the same table in Markdown for the report
  results/review.md          gold answer and model answer side by side
"""
import argparse
import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
MANUAL = RESULTS / "manual_scores.csv"
MANUAL_FIELDS = ["pair", "strategy", "claim_correct", "explanation_score", "notes"]


def read_manual():
    if not MANUAL.exists():
        return {}
    with MANUAL.open(newline="") as handle:
        return {(r["pair"], r["strategy"]): r for r in csv.DictReader(handle)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--outputs", required=True,
                        help="folder of one run, e.g. outputs/groq__openai-gpt-oss-120b")
    args = parser.parse_args()

    gold = {p.stem: json.loads(p.read_text())
            for p in sorted((ROOT / "data" / "gold").glob("pair*.json"))}
    records = [json.loads(f.read_text())
               for f in sorted(pathlib.Path(args.outputs).glob("pair*__*.json"))]
    if not records:
        raise SystemExit("No outputs found in that folder.")

    RESULTS.mkdir(exist_ok=True)
    if not MANUAL.exists():
        with MANUAL.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=MANUAL_FIELDS)
            writer.writeheader()
            for r in records:
                writer.writerow({"pair": r["pair"], "strategy": r["strategy"]})
        print(f"Created {MANUAL.relative_to(ROOT)}: fill in claim_correct (yes/partial/no) "
              "and explanation_score (1-5), then run this script again.")

    manual = read_manual()
    rows, review = [], ["# Gold answer vs model answer\n"]
    for r in records:
        g = gold[r["pair"]]
        parsed = r["parsed"] or {}
        predicted = parsed.get("conflict_type", "")
        m = manual.get((r["pair"], r["strategy"]), {})
        rows.append({
            "pair": r["pair"],
            "strategy": r["strategy"],
            "gold_type": g["conflict_type"],
            "predicted_type": predicted,
            "type_correct": "yes" if predicted == g["conflict_type"] else "no",
            "claim_correct": m.get("claim_correct", ""),
            "explanation_score": m.get("explanation_score", ""),
        })
        review += [
            f"## {r['pair']} / {r['strategy']}\n",
            f"**Gold claim:** {g['conflicting_claim']}\n",
            f"**Model claim:** {parsed.get('conflicting_claim', '(none)')}\n",
            f"**Gold explanation:** {g['explanation']}\n",
            f"**Model explanation:** {parsed.get('explanation', '(none)')}\n",
            f"**Gold type / model type:** {g['conflict_type']} / {predicted or '(none)'}\n",
        ]

    with (RESULTS / "results.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    header = ["Pair", "Strategy", "Gold type", "Predicted type",
              "Type correct", "Claim correct", "Expl. score (1-5)"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in rows:
        lines.append("| " + " | ".join(str(v) for v in row.values()) + " |")
    table = "\n".join(lines) + "\n"
    (RESULTS / "results_table.md").write_text(table)
    (RESULTS / "review.md").write_text("\n".join(review))
    print(table)


if __name__ == "__main__":
    main()
