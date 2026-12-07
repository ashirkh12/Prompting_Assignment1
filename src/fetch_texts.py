"""Download the abstract of every paper listed in data/gold/*.json from the arXiv API.

The abstracts are saved to data/texts/<pair>/paper_a.txt and paper_b.txt. Every
prompting strategy then reads the same files, so only the prompt changes.
"""
import argparse
import json
import pathlib
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
NS = {"a": "http://www.w3.org/2005/Atom"}


def arxiv_id(url):
    match = re.search(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})", url)
    if not match:
        raise ValueError(f"Not an arXiv URL: {url}")
    return match.group(1)


def squash(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def parse_entry(xml_bytes):
    """Return (title, abstract) from an arXiv API (Atom) response."""
    entry = ET.fromstring(xml_bytes).find("a:entry", NS)
    if entry is None:
        raise ValueError("arXiv returned no entry for this id")
    title = " ".join(entry.find("a:title", NS).text.split())
    summary = " ".join(entry.find("a:summary", NS).text.split())
    return title, summary


def fetch(paper_id):
    url = f"https://export.arxiv.org/api/query?id_list={paper_id}"
    with urllib.request.urlopen(url, timeout=60) as response:
        return parse_entry(response.read())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="download again")
    args = parser.parse_args()

    failed = False
    for gold_file in sorted((ROOT / "data" / "gold").glob("pair*.json")):
        gold = json.loads(gold_file.read_text())
        out_dir = ROOT / "data" / "texts" / gold_file.stem
        out_dir.mkdir(parents=True, exist_ok=True)
        for key in ("paper_a", "paper_b"):
            target = out_dir / f"{key}.txt"
            if target.exists() and not args.force:
                print(f"skip   {target.relative_to(ROOT)} (exists)")
                continue
            try:
                title, summary = fetch(arxiv_id(gold[key]["doi_or_url"]))
            except Exception as error:  # report and continue with the other papers
                print(f"ERROR  {gold_file.stem}/{key}: {error}")
                failed = True
                continue
            if squash(title) != squash(gold[key]["title"]):
                print(f"WARNING title mismatch for {gold_file.stem}/{key}: {title!r}")
            target.write_text(summary + "\n")
            print(f"saved  {target.relative_to(ROOT)}")
            time.sleep(3)  # be polite to the arXiv API
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
