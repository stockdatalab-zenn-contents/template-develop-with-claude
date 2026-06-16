"""SQL ファイルの構文チェック（sqlfluff の API を呼び出す）

対応 dialect: sqlite / db2 / tsql / postgres / mysql / oracle

実行:
    python tools/sql_parse_check.py --dialect <dialect> PATH [PATH ...]

終了コード:
    0: 違反なし
    1: 構文エラーあり
    2: 引数・実行エラー
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from sqlfluff.api import lint as sqlfluff_lint
except ImportError:
    print(
        "sqlfluff が未インストール。`pip install -e \".[sql-lint]\"` を実行してください。",
        file=sys.stderr,
    )
    sys.exit(2)


def iter_sql_files(targets: list[Path]) -> list[Path]:
    # 対象パスから .sql ファイルを再帰列挙
    files: list[Path] = []
    for t in targets:
        if t.is_file() and t.suffix == ".sql":
            files.append(t)
        elif t.is_dir():
            files.extend(sorted(t.rglob("*.sql")))
    return files


def lint_file(path: Path, dialect: str) -> list[dict]:
    # 1 ファイルを lint し、違反を dict のリストで返す
    sql = path.read_text(encoding="utf-8")
    return sqlfluff_lint(sql, dialect=dialect)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dialect", required=True)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("targets", nargs="+", type=Path)
    args = parser.parse_args(argv[1:])

    files = iter_sql_files(args.targets)
    all_violations: list[dict] = []
    for f in files:
        for v in lint_file(f, args.dialect):
            v["file"] = str(f)
            all_violations.append(v)

    if args.format == "json":
        print(json.dumps(all_violations, ensure_ascii=False, indent=2))
    else:
        for v in all_violations:
            print(
                f"[{v.get('code', '?')}] {v.get('file')}:{v.get('start_line_no', 0)}  "
                f"{v.get('description', '')}"
            )

    if all_violations:
        print(f"\n{len(all_violations)} violation(s) found", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
