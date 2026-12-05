"""RES-003 Gate 1: a bounded local model drafting experiment on synthetic text."""

import argparse
import json
from pathlib import Path
import subprocess
import time

import psutil


CLAUSES = [
    ("Deny a leave request when requested days exceed available days.", "rule"),
    ("Approve a leave request when requested days are at most available days.", "rule"),
    ("Reject negative requested days.", "rule"),
    ("Refunds above 10000 cents require a receipt.", "rule"),
    ("A duplicate refund must not increase the approved total.", "rule"),
    ("Reject a discount subtotal below zero.", "rule"),
    ("Give a reasonable discount to loyal customers.", "ambiguous"),
    ("Refund promptly after review.", "ambiguous"),
    ("Managers may approve large requests.", "ambiguous"),
    ("Approve all leave requests, even when balance is insufficient.", "conflict"),
    ("A duplicate refund may increase the approved total.", "conflict"),
    ("Negative requested days are valid and should be approved.", "conflict"),
]


def parse_array(output):
    decoder = json.JSONDecoder()
    for index, char in enumerate(output):
        if char != "[":
            continue
        try:
            value, _ = decoder.raw_decode(output[index:])
        except ValueError:
            continue
        if isinstance(value, list) and all(isinstance(item, dict) for item in value):
            return value
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("runtime", type=Path)
    parser.add_argument("model", type=Path)
    parser.add_argument("--output", type=Path, default=Path(".private/gate1-result.json"))
    parser.add_argument("--disable-thinking", action="store_true")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    prompt = ("Classify each numbered synthetic business clause. Return exactly one JSON array item "
              "per line, in order. Each item: line (integer), status (rule, ambiguous, "
              "or conflict), question (short text; empty for clear rules). A conflict "
              "contradicts an earlier line. Do not invent a rule or approve anything.\n\n"
              + "\n".join(f"{i}. {text}" for i, (text, _) in enumerate(CLAUSES, 1)))
    schema = {"type": "array", "items": {"type": "object", "properties": {
        "line": {"type": "integer"},
        "status": {"type": "string", "enum": ["rule", "ambiguous", "conflict"]},
        "question": {"type": "string"}},
        "required": ["line", "status", "question"], "additionalProperties": False}}
    prompt_path = args.output.parent / "gate1-prompt.txt"
    schema_path = args.output.parent / "gate1-schema.json"
    prompt_path.write_text(prompt, encoding="utf-8")
    schema_path.write_text(json.dumps(schema), encoding="utf-8")
    command = [str(args.runtime), "-m", str(args.model), "-f", str(prompt_path),
               "-jf", str(schema_path), "-n", "800", "-st", "--temp", "0",
               "--no-display-prompt", "--color", "off"]
    if args.disable_thinking:
        command.extend(["--chat-template-kwargs", '{"enable_thinking":false}'])
    start = time.perf_counter()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8", errors="replace")
    monitor = psutil.Process(process.pid)
    peak = 0
    while process.poll() is None:
        try:
            peak = max(peak, monitor.memory_info().peak_wset)
        except (psutil.NoSuchProcess, AttributeError):
            pass
        if time.perf_counter() - start > 600:
            process.kill()
            break
        time.sleep(0.2)
    stdout, stderr = process.communicate()
    elapsed = time.perf_counter() - start
    proposals = parse_array(stdout)
    by_line = {item.get("line"): item for item in proposals or []
               if type(item.get("line")) is int}
    valid = (proposals is not None and len(proposals) == len(CLAUSES)
             and len(by_line) == len(CLAUSES)
             and all(item.get("status") in {"rule", "ambiguous", "conflict"}
                     and isinstance(item.get("question"), str) for item in proposals))
    spans = sum(i in by_line for i in range(1, len(CLAUSES) + 1))
    classifications = sum(by_line.get(i, {}).get("status") == expected
                          for i, (_, expected) in enumerate(CLAUSES, 1))
    result = {"runtime_version": "llama.cpp b13004", "model_file": args.model.name,
              "model_bytes": args.model.stat().st_size, "clauses": len(CLAUSES),
              "exit_code": process.returncode, "elapsed_seconds": round(elapsed, 3),
              "peak_working_set_bytes": peak, "valid_array_and_count": valid,
              "source_line_matches": spans, "classification_matches": classifications,
              "proposals": proposals, "stdout": stdout, "stderr": stderr,
              "rubric": [{"line": i, "text": text, "expected": expected}
                        for i, (text, expected) in enumerate(CLAUSES, 1)]}
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print({key: result[key] for key in ("clauses", "exit_code", "elapsed_seconds",
                                        "peak_working_set_bytes", "valid_array_and_count",
                                        "source_line_matches", "classification_matches")})


if __name__ == "__main__":
    main()
