"""開発ルール集のプリセットを選択して展開するスクリプト。

リポジトリ構造（setup 前）:
    _template/rules_presets/
    ├── data_pipeline/    # データ加工向けサンプル 6 ファイル
    └── blank/            # README のみ

実行例:
    python tools/setup_rules.py --preset data_pipeline
    python tools/setup_rules.py --preset blank
    python tools/setup_rules.py --preset data_pipeline --keep

対応プリセット:
    data_pipeline / blank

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

PRESETS = ("data_pipeline", "blank")
ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "_template"
PRESETS_DIR = TEMPLATE / "rules_presets"
CONFIG = ROOT / ".template-config.toml"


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


def update_config(preset: str) -> None:
    # .template-config.toml に rules_preset を記録（追記 or 更新）
    now = datetime.now(timezone.utc).isoformat()
    if CONFIG.exists():
        # 既存設定を読み込み、rules_preset / rules_applied_at を更新
        lines = CONFIG.read_text(encoding="utf-8").splitlines()
        new_lines: list[str] = []
        rules_preset_set = False
        rules_applied_set = False
        for line in lines:
            if line.startswith("rules_preset"):
                new_lines.append(f'rules_preset = "{preset}"')
                rules_preset_set = True
            elif line.startswith("rules_applied_at"):
                new_lines.append(f'rules_applied_at = "{now}"')
                rules_applied_set = True
            else:
                new_lines.append(line)
        if not rules_preset_set:
            new_lines.append(f'rules_preset = "{preset}"')
        if not rules_applied_set:
            new_lines.append(f'rules_applied_at = "{now}"')
        CONFIG.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    else:
        CONFIG.write_text(
            "[template]\n"
            f'rules_preset = "{preset}"\n'
            f'rules_applied_at = "{now}"\n',
            encoding="utf-8",
        )


def cleanup_template_if_empty() -> None:
    # _template/ 配下に他のサブディレクトリが無ければ _template/ 自体を削除
    if not TEMPLATE.exists():
        return
    remaining = [p for p in TEMPLATE.iterdir() if p.name != "README.md"]
    if not remaining:
        shutil.rmtree(TEMPLATE, ignore_errors=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="開発ルール集プリセットを選択して references/develop_rules/ に展開"
    )
    parser.add_argument("--preset", required=True, choices=PRESETS)
    parser.add_argument(
        "--keep",
        action="store_true",
        help="rules_presets/ を残置（後で別プリセットに切替可能）",
    )
    args = parser.parse_args(argv[1:])

    preset_dir = PRESETS_DIR / args.preset
    if not preset_dir.exists():
        print(f"プリセットが存在しません: {preset_dir}", file=sys.stderr)
        return 2

    # 1. プリセット配下をルートに展開
    copy_tree(preset_dir, ROOT)

    # 2. .template-config.toml に記録
    update_config(args.preset)

    # 3. rules_presets/ 削除（--keep で抑止可）
    if not args.keep:
        shutil.rmtree(PRESETS_DIR, ignore_errors=True)
        cleanup_template_if_empty()

    print(f"ルールプリセット '{args.preset}' を適用しました")
    if args.preset == "data_pipeline":
        print("展開先: references/develop_rules/")
        print("カスタマイズ方針: プロジェクトに応じて取捨選択・拡張を推奨")
    elif args.preset == "blank":
        print("references/develop_rules/README.md のみ展開")
        print("プロジェクト固有ルールを順次追加してください")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
