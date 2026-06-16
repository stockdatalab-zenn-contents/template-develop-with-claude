"""SQL 検証結果（parse + run）の Markdown レポート生成

実行:
    python tools/sql_check_report.py \
        --parse-result parse.json \
        --run-result run.json \
        --dialect db2 \
        --out report.md

各 JSON は sql_parse_check.py / sql_dummy_runner.py の `--format json` 出力。

終了コード:
    0: 正常生成
    2: 引数・実行エラー
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def render_parse(parse: list[dict]) -> str:
    if not parse:
        return "- 構文: ✅ OK（違反なし）\n"
    lines = ["- 構文: ❌ NG（違反あり）\n"]
    for v in parse:
        lines.append(
            f"  - `[{v.get('code', '?')}]` "
            f"`{v.get('file')}:{v.get('start_line_no', 0)}` "
            f"{v.get('description', '')}\n"
        )
    return "".join(lines)


def render_run(run: list[dict]) -> str:
    if not run:
        return "- 実行: ⏭ 検証なし\n"
    lines = []
    for r in run:
        emoji = {"ok": "✅", "error": "❌", "skip": "⏭"}.get(r["status"], "❓")
        lines.append(f"- {r['name']}: {emoji} {r['status'].upper()}")
        if r.get("detail"):
            lines.append(f" — `{r['detail']}`")
        lines.append("\n")
    return "".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parse-result", type=Path)
    parser.add_argument("--run-result", type=Path)
    parser.add_argument("--dialect", required=True)
    parser.add_argument("--out", type=Path, default=Path("sql_check_report.md"))
    args = parser.parse_args(argv[1:])

    parse_data: list[dict] = []
    if args.parse_result and args.parse_result.exists():
        parse_data = json.loads(args.parse_result.read_text(encoding="utf-8"))

    run_data: list[dict] = []
    if args.run_result and args.run_result.exists():
        run_data = json.loads(args.run_result.read_text(encoding="utf-8"))

    md = [
        "# Claude SQL 簡易検証レポート\n",
        f"\n- dialect: `{args.dialect}`\n\n",
        "## 構文チェック（sqlfluff）\n\n",
        render_parse(parse_data),
        "\n## 実行時エラー検証（実 DB）\n\n",
        render_run(run_data),
    ]
    args.out.write_text("".join(md), encoding="utf-8")
    print(f"レポート出力: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
