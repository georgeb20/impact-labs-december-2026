#!/usr/bin/env python3
"""Developer run: the whole morning check from the terminal, using the Claude API for the two language steps.

At the food bank the Skill does the same thing inside the Claude app (Claude reads the comments and
writes the emails itself), so no API key is needed there. This script is for testing and for the sample output.

    export ANTHROPIC_API_KEY=...        # or: set -a; . ~/hackathon/.env; set +a
    python dev/run_local.py --data ../data --work sample_output

Model output is cached in WORK/cache/ by input hash, so re-runs are instant and repeatable.
"""
import argparse, hashlib, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from typing import List, Literal, Optional

import anthropic
from pydantic import BaseModel

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
EXTRACT_MODEL = "claude-sonnet-5-5"
EMAIL_MODEL = "claude-opus-5-5"


class Item(BaseModel):
    type: Literal["limit", "cancel", "request", "swap", "question", "timing", "other"]
    quote: str
    item_code: Optional[str] = None
    item_text: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    storage_limit: Optional[Literal["frozen", "refrigerated"]] = None
    swap_out_item_code: Optional[str] = None
    language: Literal["en", "es"]


class Extraction(BaseModel):
    comment: str
    items: List[Item]


class ExtractionBatch(BaseModel):
    extractions: List[Extraction]


class Email(BaseModel):
    subject: str
    body: str


def sh(*a):
    r = subprocess.run([sys.executable, os.path.join(SKILL, "alerts.py"), *a], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        sys.exit(r.stderr)


def cached(work, kind, payload, fn):
    os.makedirs(os.path.join(work, "cache"), exist_ok=True)
    key = hashlib.sha256((kind + json.dumps(payload, sort_keys=True)).encode()).hexdigest()[:16]
    path = os.path.join(work, "cache", f"{kind}-{key}.json")
    if os.path.exists(path):
        return json.load(open(path))
    out = fn()
    json.dump(out, open(path, "w"), indent=1, ensure_ascii=False)
    return out


def read_skill_section(name):
    text = open(os.path.join(SKILL, "SKILL.md")).read()
    start = text.index(f"<!-- {name} -->")
    end = text.index(f"<!-- /{name} -->")
    return text[start:end]


def extract(client, work, ctr):
    rules = read_skill_section("extraction-rules")
    food = json.dumps(ctr["food_list"])
    comments = ctr["distinct_comments"]
    chunks = [comments[i:i + 15] for i in range(0, len(comments), 15)]

    def run(chunk):
        def call():
            r = client.messages.parse(
                model=EXTRACT_MODEL, max_tokens=16000, output_config={"effort": "medium"},
                system=[{"type": "text", "text": rules + "\n\nFOOD LIST (item_code, description, storage, packing):\n" + food,
                         "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": "Read these pantry order comments. Return one extraction per comment, "
                           "with the comment text copied exactly.\n\n" + json.dumps(chunk, ensure_ascii=False)}],
                output_format=ExtractionBatch)
            if r.stop_reason == "refusal":
                raise RuntimeError("refused")
            return r.parsed_output.model_dump()
        return cached(work, "extract", {"m": EXTRACT_MODEL, "rules": rules, "c": chunk}, call)

    with ThreadPoolExecutor(6) as ex:
        results = list(ex.map(run, chunks))
    got = {e["comment"]: e for r in results for e in r["extractions"]}
    missing = [c for c in comments if c not in got]
    if missing:
        print(f"warning: {len(missing)} comments not returned verbatim; matching loosely")
        norm = {k.strip().lower(): v for k, v in got.items()}
        for c in missing:
            if c.strip().lower() in norm:
                got[c] = dict(norm[c.strip().lower()], comment=c)
    return {"model": EXTRACT_MODEL, "extractions": [got[c] for c in comments if c in got]}


def draft(client, work, pantries):
    guide = read_skill_section("email-rules") + "\n\nTEMPLATE:\n" + open(os.path.join(SKILL, "email_template.md")).read()

    def one(p):
        def call():
            r = client.messages.parse(
                model=EMAIL_MODEL, max_tokens=4000, output_config={"effort": "low"},
                system=[{"type": "text", "text": guide, "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": "Write the email for this pantry. Facts (the only facts you may use):\n"
                           + json.dumps({k: v for k, v in p.items() if k not in ("context", "all_alerts", "reply_needed")}, ensure_ascii=False)}],
                output_format=Email)
            if r.stop_reason == "refusal":
                return {"subject": "", "body": "(draft declined - write by hand)"}
            return r.parsed_output.model_dump()
        e = cached(work, "email", {"m": EMAIL_MODEL, "g": guide, "p": p}, call)
        return {"partner_id": p["partner_id"], "lang": p["lang"], **e}

    with ThreadPoolExecutor(8) as ex:
        return {"model": EMAIL_MODEL, "emails": list(ex.map(one, [p for p in pantries if p.get("needs_email", True)]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--work", default="sample_output")
    ap.add_argument("--limit-emails", type=int, default=0, help="only draft the first N pantries (testing)")
    a = ap.parse_args()
    client = anthropic.Anthropic()

    sh("prepare", "--data", a.data, "--work", a.work)
    ctr = json.load(open(os.path.join(a.work, "comments_to_read.json")))
    ex = extract(client, a.work, ctr)
    json.dump(ex, open(os.path.join(a.work, "extractions.json"), "w"), indent=1, ensure_ascii=False)
    print(f"Claude read {len(ex['extractions'])} distinct comments.")

    sh("check", "--data", a.data, "--work", a.work)
    P = json.load(open(os.path.join(a.work, "pantries.json")))["pantries"]
    if a.limit_emails:
        P = P[:a.limit_emails]
    em = draft(client, a.work, P)
    json.dump(em, open(os.path.join(a.work, "emails.json"), "w"), indent=1, ensure_ascii=False)
    print(f"Claude drafted {len(em['emails'])} emails.")

    sh("excel", "--data", a.data, "--work", a.work)


if __name__ == "__main__":
    main()
