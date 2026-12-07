# Detecting scientific conflicts with prompting (Assignment 1)

Give a language model the abstracts of two papers, ask it to name the claim they
disagree on, and compare its answer with a hand-written gold label.

- 3 paper pairs, each with a gold-label JSON in `data/gold/`
- 2 prompting strategies in `prompts/`: `zero_shot` (direct instruction) and
  `structured` (extract claim, method, data and result per paper, compare, then label)
- Python 3.9 or newer, standard library only (nothing to install)

## Reproduce the results

1. **Free API key.** Create a key at <https://console.groq.com> (free plan, no card),
   then `cp .env.example .env` and paste the key into `.env`.
2. **Set your name in the gold files** (replaces the `yourlastname` placeholder):
   `python -c "import pathlib;[p.write_text(p.read_text().replace('yourlastname','YOURNAME')) for p in pathlib.Path('data/gold').glob('*.json')]"`
3. **Download the abstracts** (cached in `data/texts/`, same text for every strategy):
   `python src/fetch_texts.py`
4. **Run both strategies on all three pairs** (6 model calls, about 3 minutes):
   `python src/run_experiment.py`
   Outputs go to `outputs/groq__openai-gpt-oss-120b/` as one JSON file per pair and
   strategy. Each file contains the exact prompt, the raw reply and the parsed JSON.
5. **Build the results table:**
   `python src/evaluate.py --outputs outputs/groq__openai-gpt-oss-120b`
   This writes `results/review.md` (gold answer next to model answer). Read it, fill in
   `claim_correct` (yes/partial/no) and `explanation_score` (1-5) in
   `results/manual_scores.csv`, and run the command again to get `results/results_table.md`.

Model replies can differ slightly between runs even at temperature 0. The saved files in
`outputs/` are the ones used in the report.

## Other models

- Local: `python src/run_experiment.py --provider ollama --model llama3.1:8b`
  (install Ollama and run `ollama pull llama3.1:8b` first)
- Any OpenAI-compatible endpoint: set `LLM_BASE_URL`, `LLM_MODEL` and `LLM_API_KEY` in
  `.env`, then use `--provider custom`
- Offline test of the pipeline without a key: `--provider mock`
- Free tiers limit tokens per minute, so calls are spaced by `--delay` seconds (default 30).
  Existing outputs are skipped, so you can simply rerun after an interruption.

## Layout

    data/gold/    gold labels (pair1.json, pair2.json, pair3.json)
    data/texts/   abstracts fetched from arXiv
    prompts/      the prompts and the conflict-type definitions
    src/          fetch_texts.py, run_experiment.py, evaluate.py, llm.py
    outputs/      model outputs, one folder per model
    results/      manual scores and the results table

## AI tools used

Add here which AI tools you used and for what (also required in the report).
