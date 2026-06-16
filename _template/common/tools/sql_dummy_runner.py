"""DDL + ダミーデータ INSERT + 検証 SQL を実 DB で実行し、例外発生有無を返す

実行:
    python tools/sql_dummy_runner.py \
        --database-url "sqlite:///:memory:" \
        --ddl path/to/schema.sql \
        --fixtures path/to/fixtures.sql \
        --query path/to/query.sql

対応 DB:
    SQLAlchemy が対応する全 dialect（DATABASE_URL に従う）

終了コード:
    0: 全て正常実行
    1: いずれかで例外発生
    2: 引数・実行エラー
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.exc import SQLAlchemyError
except ImportError:
    print(
        "SQLAlchemy が未インストール。`pip install -e \".[db]\"` を実行してください。",
        file=sys.stderr,
    )
    sys.exit(2)


@dataclass
class StepResult:
    name: str
    status: str  # "ok" / "error" / "skip"
    detail: str = ""


def split_statements(sql: str) -> list[str]:
    # SQL ファイルを `;` 区切りで複数ステートメントに分解
    stmts: list[str] = []
    buf: list[str] = []
    for line in sql.splitlines():
        if line.strip().startswith("--"):
            continue
        buf.append(line)
        if line.rstrip().endswith(";"):
            stmt = "\n".join(buf).strip().rstrip(";").strip()
            if stmt:
                stmts.append(stmt)
            buf = []
    tail = "\n".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts


def run_sql_file(engine, label: str, path: Path) -> StepResult:
    # SQL ファイルを 1 ステートメントずつ実行
    if not path or not path.exists():
        return StepResult(name=label, status="skip", detail="ファイル不在")
    sql = path.read_text(encoding="utf-8")
    try:
        with engine.begin() as conn:
            for stmt in split_statements(sql):
                conn.execute(text(stmt))
        return StepResult(name=label, status="ok")
    except SQLAlchemyError as e:
        return StepResult(name=label, status="error", detail=str(e))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--database-url",
        default=os.environ.get("DATABASE_URL", "sqlite:///:memory:"),
    )
    parser.add_argument("--ddl", type=Path)
    parser.add_argument("--fixtures", type=Path)
    parser.add_argument("--query", type=Path)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv[1:])

    try:
        engine = create_engine(args.database_url)
    except Exception as e:
        print(f"engine 作成失敗: {e}", file=sys.stderr)
        return 2

    results: list[StepResult] = [
        run_sql_file(engine, "ddl", args.ddl) if args.ddl else StepResult("ddl", "skip", "--ddl 未指定"),
        run_sql_file(engine, "fixtures", args.fixtures) if args.fixtures else StepResult("fixtures", "skip", "--fixtures 未指定"),
        run_sql_file(engine, "query", args.query) if args.query else StepResult("query", "skip", "--query 未指定"),
    ]

    if args.format == "json":
        print(json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"[{r.status.upper()}] {r.name}  {r.detail}")

    has_error = any(r.status == "error" for r in results)
    return 1 if has_error else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
