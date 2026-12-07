# Detecting scientific conflicts with prompting (Assignment 1)

Give a language model the abstracts of two papers, ask it to name the claim they
disagree on, and compare its answer with a hand-written gold label.

- 3 paper pairs, each with a gold-label JSON in `data/gold/`
- 2 prompting strategies in `prompts/`: `zero_shot` (direct instruction) and
  `structured` (extract claim, method, data and result per paper, compare, then label)
- Model under test: `openai/gpt-oss-120b` on Groq's free plan, temperature 0
- Python 3.9 or newer, standard library only (nothing to install)

## The three pairs

| Pair | Papers | Conflict type (gold) |
|---|---|---|
| pair1 | Winterbottom et al. 2020 (arXiv 2012.10210) vs Madvil, Bitton and Schwartz 2023 (arXiv 2307.04532), TVQA modality bias | methodological_disagreement |
| pair2 | Kaplan et al. 2020 (arXiv 2001.08361) vs Hoffmann et al. 2022 (arXiv 2203.15556), compute-optimal scaling | effect_size_disagreement |
| pair3 | Wei et al. 2022 (arXiv 2206.07682) vs Schaeffer, Miranda and Koyejo 2023 (arXiv 2304.15004), emergent abilities | methodological_disagreement |

## Reproduce the results

1. **Free API key.** Create a key at <https://console.groq.com> (free plan, no card).
   Copy `.env.example` to `.env` and put the key in `.env` only. `.env` is git-ignored;
   never commit a key.
   - macOS/Linux: `cp .env.example .env`
   - Windows PowerShell: `copy .env.example .env`
2. **Windows only:** run `$env:PYTHONUTF8 = "1"` in the terminal first. Without it, printing
   some characters in the abstracts fails with a `UnicodeEncodeError`.
3. **Download the abstracts** (cached in `data/texts/`, so both strategies see identical text):
   `python src/fetch_texts.py`
4. **Run both strategies on all three pairs** (6 model calls, takes about 3 minutes because of the rate-limit delay):
   `python src/run_experiment.py`
   Outputs go to `outputs/groq__openai-gpt-oss-120b/`, one JSON file per pair and strategy,
   containing the exact prompt, the raw reply and the parsed JSON. Titles and authors are
   not shown to the model.
5. **Build the review and results table:**
   `python src/evaluate.py --outputs outputs/groq__openai-gpt-oss-120b`
   This writes `results/review.md` (gold answer next to model answer) and
   `results/results.csv`. Scores for claim correctness and explanation quality are entered
   manually in `results/manual_scores.csv` (claim_correct: yes/partial/no, explanation_score: 1-5);
   re-running the command then produces `results/results_table.md`.

Model replies might differ slightly between runs even at temperature 0. The saved files in
`outputs/` and `results/` are the ones used in the report.

## Layout

    data/gold/    gold labels (pair1.json, pair2.json, pair3.json)
    data/texts/   abstracts fetched from arXiv
    prompts/      the two prompts and the conflict-type definitions
    src/          fetch_texts.py, run_experiment.py, evaluate.py, llm.py
    outputs/      model outputs, one folder per model
    results/      manual scores, review file and results table

## AI tools used

I used Claude for writing the Python scirpt and fixing errors in it, helping me understand the two TVQA papers in Pair 1, the pair I knew the least, polish only the wording of the explanation of gold-label JSON files, and suggesting which free open-source model to test, which led me to gpt-oss-120b on Groq.
