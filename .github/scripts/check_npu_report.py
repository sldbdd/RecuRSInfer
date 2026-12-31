"""Gate an Ascend E2E verified.json on correctness and bounded throughput regression.

Adoption ("passes") is intentionally informational: a valid experiment may keep the
incumbent policy when the new policy wins on correctness but loses on throughput.
"""

import argparse
import json
import os
from pathlib import Path

BLOCKING_GATES = ("correct", "no_preemption")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--tolerance", type=float, default=0.05)
    args = parser.parse_args()

    report = json.loads(args.report.read_text(encoding="utf8"))
    results = report["results"]
    native = results["native"]["tok_s"]
    train = results["train"]["tok_s"]
    gain = train / native - 1
    failed = report["comparisons"]["native"]["failed"]
    blocking = [gate for gate in failed if gate in BLOCKING_GATES]

    lines = [
        "| arm | tokens/s | goodput | correct |",
        "|---|---:|---:|---:|",
    ]
    for name, row in results.items():
        lines.append(f"| {name} | {row['tok_s']:.2f} | {row['goodput']:.3f} | {row['correct']} |")
    lines.extend(
        [
            "",
            f"RSI 训练策略相对原生吞吐: {gain:+.2%} (允许最大回退 {-args.tolerance:.0%})",
            f"采纳检查（信息性）: passes={report['passes']}, adoption_failed={report['adoption_failed']}",
        ]
    )
    text = "\n".join(lines) + "\n"
    print(text, end="")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf8") as stream:
            stream.write(text)

    errors = []
    if blocking:
        errors.append(f"正确性/完整性门禁未通过: {blocking}")
    if gain < -args.tolerance:
        errors.append(f"吞吐回退 {gain:.2%} 超过阈值 {-args.tolerance:.0%}")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
