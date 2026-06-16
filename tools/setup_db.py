"""DB dialect を選択して variant 構成をルートに展開するスクリプト。

リポジトリ構造（setup 前）:
    _template/
    ├── common/      # 全 dialect 共通の追加ファイル
    └── variants/    # dialect 別差分（sqlite / db2 / mssql）

実行例:
    python tools/setup_db.py --db db2                    # DB あり setup（DB2）
    python tools/setup_db.py --db sqlite                 # SQLite で setup
    python tools/setup_db.py --db mssql                  # SQL Server で setup
    python tools/setup_db.py --no-db                      # DB なし setup
    python tools/setup_db.py --no-db --keep-variants      # DB なし、後で追加可能
    python tools/setup_db.py --db db2 --keep-script       # script 自身を残す

対応 dialect:
    sqlite / db2 / mssql

終了コード:
    0: 正常 setup
    2: 引数・実行エラー
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

DIALECTS = ("sqlite", "db2", "mssql")
ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "_template"
COMMON = TEMPLATE / "common"
VARIANTS = TEMPLATE / "variants"
CONFIG = ROOT / ".template-config.toml"

# DB なし setup 時に削除する SQL 関連ファイル / ディレクトリ
SQL_RELATED_PATHS = [
    "app/source/sql",
    "tests/fixtures/sql",
    "migrations",
    ".github/workflows/sql-check.yml",
    "tools/sql_parse_check.py",
    "tools/sql_dummy_runner.py",
    "tools/sql_check_report.py",
    "docs/overview/sql_check_workflow.md",
    "docs/overview/db_schema.md",
    "docs/overview/db_connection.md",
    "docs/overview/dialect_notes.md",
]


def copy_tree(src: Path, dst: Path) -> None:
    # ディレクトリツリーを再帰的にコピー（既存ファイル上書き）
    if not src.exists():
        return
    for path in src.rglob("*"):
        if path.is_dir():
            continue
        rel = path.relative_to(src)
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def append_gitignore(fragment: Path) -> None:
    # variants/<dialect>/.gitignore.fragment を ROOT/.gitignore に追記
    if not fragment.exists():
        return
    gitignore = ROOT / ".gitignore"
    existing = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
    addition = fragment.read_text(encoding="utf-8")
    if addition.strip() and addition.strip() in existing:
        return
    with gitignore.open("a", encoding="utf-8") as f:
        f.write(f"\n# === {fragment.parent.name} variant 用 ===\n")
        f.write(addition)


def remove_sql_related() -> None:
    # DB なし setup 時、SQL 関連ファイルをルートから削除
    for rel in SQL_RELATED_PATHS:
        target = ROOT / rel
        if target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
        elif target.is_file():
            target.unlink(missing_ok=True)


def write_config(db: str, keep_variants: bool) -> None:
    # setup 状態を .template-config.toml に記録
    now = datetime.now(timezone.utc).isoformat()
    CONFIG.write_text(
        "[template]\n"
        f'db = "{db}"\n'
        f'applied_at = "{now}"\n'
        f"keep_variants = {'true' if keep_variants else 'false'}\n",
        encoding="utf-8",
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="DB dialect を選択して variant 構成をルートに展開"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--db", choices=DIALECTS, help="採用する dialect")
    group.add_argument("--no-db", action="store_true", help="DB なしで setup")
    parser.add_argument(
        "--keep-variants",
        action="store_true",
        help="variants/ を残置（後日 --db <dialect> で追加可能）",
    )
    parser.add_argument(
        "--keep-script",
        action="store_true",
        help="setup script 自身を削除しない",
    )
    args = parser.parse_args(argv[1:])

    # 1. common/ をルートに展開
    if COMMON.exists():
        copy_tree(COMMON, ROOT)

    if args.no_db:
        # DB なし setup
        remove_sql_related()
        if not args.keep_variants:
            write_config(db="none", keep_variants=False)
        else:
            write_config(db="pending", keep_variants=True)
    else:
        # DB あり setup
        variant_dir = VARIANTS / args.db
        if not variant_dir.exists():
            print(f"variant が存在しません: {variant_dir}", file=sys.stderr)
            return 2
        copy_tree(variant_dir, ROOT)
        append_gitignore(variant_dir / ".gitignore.fragment")
        write_config(db=args.db, keep_variants=args.keep_variants)

    # 2. common/ と variants/ を削除（--keep-variants 時は variants/ を残置）
    if not args.keep_variants:
        shutil.rmtree(COMMON, ignore_errors=True)
        shutil.rmtree(VARIANTS, ignore_errors=True)
        # _template/ 内に他のサブディレクトリ（rules_presets/ 等）が無ければ _template/ 自体も削除
        if TEMPLATE.exists():
            remaining = [p for p in TEMPLATE.iterdir() if p.name != "README.md"]
            if not remaining:
                shutil.rmtree(TEMPLATE, ignore_errors=True)

    # 3. setup script 自身を削除（--keep-script / --keep-variants で抑止）
    if not args.keep_script and not args.keep_variants:
        Path(__file__).unlink(missing_ok=True)

    # 4. メッセージ出力
    if args.no_db:
        print("DB なしで setup しました（純粋 Python プロジェクト）")
        if args.keep_variants:
            print("DB を追加する際: python tools/setup_db.py --db <dialect>")
        print("次のステップ:")
        print('  pip install -e ".[dev]"')
    else:
        print(f"{args.db} 構成を適用しました")
        print("次のステップ:")
        print('  pip install -e ".[dev,db,sql-lint,sql-check]"')
    print("  pre-commit install")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
