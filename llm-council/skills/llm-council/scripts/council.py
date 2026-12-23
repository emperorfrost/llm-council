#!/usr/bin/env python3
"""Bookkeeping for a council run: anonymize, de-anonymize, write the transcript.

  council.py order  RUN --advisors a,b,c [--reviewers x,y]   writes RUN/mapping.json
  council.py decode RUN      RUN/reviews/*.md -> RUN/reviews-decoded.md
  council.py transcript RUN  assembles RUN/transcript.md

RUN holds question.md, brief.md, outsider-brief.md, advisors/<seat>.md,
reviews/<seat>.md, verdict.md and, optionally, roster.md.
"""
import argparse, json, random, re, sys
from pathlib import Path

NAMES = {"contrarian": "The Contrarian", "first-principles": "The First Principles Thinker",
         "expansionist": "The Expansionist", "outsider": "The Outsider", "executor": "The Executor"}
LETTERS = "ABCDE"
JOIN = r"(?:\s*(?:,\s*and|,\s*or|,|and|or|&|/|vs\.?)\s*)"
REF = re.compile(rf"\b[Rr]esponses?\s+([A-E])\b((?:{JOIN}(?:[Rr]esponse\s+)?[A-E]\b)*)")


def read(path):
    if not path.is_file() or not path.read_text(encoding="utf-8").strip():
        sys.exit(f"missing or empty: {path}")
    return path.read_text(encoding="utf-8").strip()


def seats(text):
    out = [s.strip() for s in text.split(",") if s.strip()]
    bad = [s for s in out if s not in NAMES]
    if bad or not out or len(set(out)) != len(out):
        sys.exit(f"bad seat list {text!r}; use distinct names from {', '.join(NAMES)}")
    return out


def order(run, advisors, reviewers):
    """Rotate one random order so no response keeps the same slot for every reviewer."""
    rng = random.SystemRandom()
    base = rng.sample(advisors, len(advisors))
    shifts = rng.sample(range(len(base)), len(base))
    mapping = {}
    for i, reviewer in enumerate(reviewers):
        k = shifts[i % len(shifts)]
        mapping[reviewer] = dict(zip(LETTERS, base[k:] + base[:k]))
    (run / "mapping.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    for reviewer, m in mapping.items():
        print(f"{reviewer}: " + "  ".join(f"{l}={s}" for l, s in m.items()))


def decode_text(text, m):
    def name(letter):
        return NAMES[m[letter]] if letter in m else f"Response {letter}"

    def sub(match):
        rest = re.sub(r"(?:[Rr]esponse\s+)?\b([A-E])\b", lambda x: name(x[1]), match[2])
        return name(match[1]) + rest
    return REF.sub(sub, text)


def decode(run):
    mapping = json.loads(read(run / "mapping.json"))
    parts = []
    for reviewer, m in mapping.items():
        path = run / "reviews" / f"{reviewer}.md"
        if not path.is_file():
            parts.append(f"### Reviewer: {NAMES[reviewer]}\n\n[This review is missing.]")
            print(f"WARNING no review from {reviewer}")
            continue
        text = decode_text(read(path), m)
        # "A" is also an ordinary word, so only B-E can be checked for leftovers.
        left = sorted(set(re.findall(r"(?<![\w'])[B-E](?![\w'])", text)))
        if left:
            print(f"CHECK {reviewer}: bare letters {', '.join(left)} may still need replacing")
        parts.append(f"### Reviewer: {NAMES[reviewer]}\n\n{text}")
    (run / "reviews-decoded.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(run / "reviews-decoded.md")


def transcript(run):
    mapping = json.loads(read(run / "mapping.json"))
    out = ["# Council transcript", "## Original question", read(run / "question.md"),
           "## Brief", read(run / "brief.md")]
    if (run / "outsider-brief.md").is_file():
        out += ["## Brief given to the Outsider", read(run / "outsider-brief.md")]
    if (run / "roster.md").is_file():
        out += ["## Agents that ran", read(run / "roster.md")]
    out.append("## Advisor responses")
    for seat in sorted({s for m in mapping.values() for s in m.values()}, key=list(NAMES).index):
        out += [f"### {NAMES[seat]}", read(run / "advisors" / f"{seat}.md")]
    out += ["## Peer reviews (names restored)", read(run / "reviews-decoded.md"),
            "## Anonymization mapping"]
    out.append("\n".join(f"- {NAMES[r]} saw: " + ", ".join(f"{l} = {NAMES[s]}" for l, s in m.items())
                         for r, m in mapping.items()))
    out += ["## Chairman's verdict", read(run / "verdict.md")]
    (run / "transcript.md").write_text("\n\n".join(out) + "\n", encoding="utf-8")
    print(run / "transcript.md")


p = argparse.ArgumentParser()
p.add_argument("command", choices=["order", "decode", "transcript"])
p.add_argument("run", type=Path)
p.add_argument("--advisors", default=",".join(NAMES))
p.add_argument("--reviewers")

if __name__ == "__main__":
    a = p.parse_args()
    if not a.run.is_dir():
        sys.exit(f"no such run folder: {a.run}")
    if a.command == "order":
        adv = seats(a.advisors)
        order(a.run, adv, seats(a.reviewers) if a.reviewers else adv)
    else:
        {"decode": decode, "transcript": transcript}[a.command](a.run)
