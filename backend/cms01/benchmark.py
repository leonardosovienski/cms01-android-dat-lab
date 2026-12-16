"""Reproducible manufacturer-neutral CMS-01 benchmark. Core-only, consent-based, no paid calls by default."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
import math
import os
from pathlib import Path
import re
from time import perf_counter
from .core import Core, EchoVision, OpenAIVision

AREAS = {"linguagens", "humanas", "natureza", "matematica", "geral"}
MODALITIES = {"digital_text", "digital_image", "phone_photo", "glasses_photo", "synthetic"}
SOURCES = {"simulator", "phone", "meta", "rokid", "diy"}
MIMES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,70}$")

class ManifestError(ValueError): pass

def load_manifest(path, root):
    root = Path(root).resolve()
    if not root.is_dir(): raise ManifestError("IMAGE_ROOT_NOT_FOUND")
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    if doc.get("schema_version") != 1 or doc.get("authorized_lab") is not True:
        raise ManifestError("AUTHORIZED_LAB_SCHEMA_REQUIRED")
    items = doc.get("cases")
    if not isinstance(items, list) or not 1 <= len(items) <= 500:
        raise ManifestError("CASE_COUNT_INVALID")
    cases, seen = [], set()
    for row in items:
        if not isinstance(row, dict): raise ManifestError("CASE_INVALID")
        cid = row.get("case_id")
        if not isinstance(cid, str) or not ID_RE.fullmatch(cid) or cid in seen:
            raise ManifestError("CASE_ID_INVALID_OR_DUPLICATE")
        seen.add(cid)
        if row.get("area") not in AREAS or row.get("modality") not in MODALITIES or row.get("source") not in SOURCES:
            raise ManifestError("METADATA_INVALID")
        rel = row.get("image")
        if not isinstance(rel, str) or not rel or Path(rel).is_absolute():
            raise ManifestError("IMAGE_PATH_INVALID")
        image = (root / rel).resolve()
        if not image.is_relative_to(root): raise ManifestError("IMAGE_OUTSIDE_ROOT")
        if not image.is_file(): raise ManifestError("IMAGE_NOT_FOUND")
        mime = MIMES.get(image.suffix.lower())
        if not mime: raise ManifestError("IMAGE_EXTENSION_UNSUPPORTED")
        expected = row.get("expected_answer")
        if expected is not None and (not isinstance(expected, str) or not expected.strip() or len(expected) > 200):
            raise ManifestError("EXPECTED_INVALID")
        cases.append({**row, "image_path": image, "mime": mime})
    return cases

def percentile(values, q):
    return round(sorted(values)[math.ceil(q * len(values)) - 1], 3) if values else None

def normalize(text):
    return " ".join(text.strip().casefold().split())

def summarize(rows):
    groups = defaultdict(list)
    for r in rows: groups[r["modality"]].append(r)
    def one(data):
        scored = [r for r in data if r["has_reference"]]
        return {
            "cases": len(data), "scored": len(scored),
            "correct": sum(r["correct"] is True for r in scored),
            "accuracy": round(sum(r["correct"] is True for r in scored) / len(scored), 4) if scored else None,
            "answer_coverage": round(sum(r["status"] == "ANSWER" for r in data) / len(data), 4) if data else None,
            "status_counts": dict(Counter(r["status"] for r in data)),
            "p50_core_wall_ms": percentile([r["core_wall_ms"] for r in data], 0.5),
            "p95_core_wall_ms": percentile([r["core_wall_ms"] for r in data], 0.95),
        }
    return {**one(rows), "by_modality": {k: one(v) for k, v in sorted(groups.items())},
            "capture_ms": None, "display_ms": None, "tri_score": None,
            "note": "Only Core timing; no camera, display or physical tests."}

def run_cases(core, cases, *, timeout=25):
    rows = []
    for c in cases:
        image = c["image_path"].read_bytes()
        t = perf_counter()
        result = core.analyze("bench_" + c["case_id"], image, c["mime"], source=c["source"], timeout=timeout)
        elapsed = round((perf_counter()-t)*1000, 3)
        reference = c.get("expected_answer")
        rows.append({
            "case_id": c["case_id"], "area": c["area"], "modality": c["modality"],
            "source": c["source"], "mime": c["mime"], "operation_id": result["operation_id"],
            "image_sha256": result["image_sha256"], "status": result["status"],
            "error_code": result["error_code"], "has_reference": reference is not None,
            "correct": (result["status"] == "ANSWER" and normalize(result["answer"]) == normalize(reference))
                if reference is not None else None,
            "core_wall_ms": elapsed, "core_provider_ms": result["elapsed_ms"],
        })
    return {"schema_version": 1, "runs": rows, "summary": summarize(rows),
            "evidence": "LOCAL_CORE_ONLY", "images_persisted_in_report": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", required=True)
    p.add_argument("--root", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--provider", choices=["echo", "openai"], default="echo")
    p.add_argument("--allow-paid-api", action="store_true")
    args = p.parse_args()
    if args.provider == "openai" and not args.allow_paid_api:
        p.error("Explicit --allow-paid-api required for OpenAI calls")
    provider = (EchoVision() if args.provider == "echo" else
                OpenAIVision(os.environ.get("OPENAI_API_KEY"), os.environ.get("OPENAI_MODEL", "")))
    cases = load_manifest(args.manifest, args.root)
    core = Core(provider)
    try: result = run_cases(core, cases)
    finally: core.close()
    result["provider"] = args.provider
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))

if __name__ == "__main__": main()
