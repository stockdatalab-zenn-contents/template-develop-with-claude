"""プロジェクト固有 MUST ルール検査スクリプト

対応ルール:
  RULE-D1: pd.read_csv() に dtype=str を指定する
  RULE-D3: str.contains() に regex=False, na=False を指定する
  RULE-D8: to_csv() / write_csv() に encoding を明示する（BOM 制御）
  RULE-L1: tqdm() に file=sys.stdout を指定する

参照:
  references/develop_rules/開発ルール_データ加工.md
  references/develop_rules/開発ルール_ログ出力.md

実行:
  python tools/check_project_rules.py PATH [PATH ...]

終了コード:
  0: 違反なし
  1: 違反あり
  2: 引数・実行エラー
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path


def _has_kwarg(call: ast.Call, name: str, expected: object | None = None) -> bool:
    # 指定 keyword 引数の有無を判定。expected 指定時はリテラル値も照合
    for kw in call.keywords:
        if kw.arg != name:
            continue
        if expected is None:
            return True
        return isinstance(kw.value, ast.Constant) and kw.value.value == expected
    return False


def _attr_chain(node: ast.AST) -> str:
    # Attribute / Name のドット記法を文字列化（例: pd.read_csv）
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def check_d1(tree: ast.AST, path: Path) -> list[str]:
    # RULE-D1: pd.read_csv() に dtype=str
    violations: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _attr_chain(node.func)
        if not name.endswith("read_csv"):
            continue
        if not _has_kwarg(node, "dtype", "str"):
            violations.append(
                f"[RULE-D1] {path}:{node.lineno}  "
                f"{name}() に dtype=str が指定されていない"
            )
    return violations


def check_d3(tree: ast.AST, path: Path) -> list[str]:
    # RULE-D3: str.contains() に regex=False, na=False
    violations: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute) or node.func.attr != "contains":
            continue
        if not (_has_kwarg(node, "regex", False) and _has_kwarg(node, "na", False)):
            violations.append(
                f"[RULE-D3] {path}:{node.lineno}  "
                f"str.contains() に regex=False, na=False が指定されていない"
            )
    return violations


def check_d8(tree: ast.AST, path: Path) -> list[str]:
    # RULE-D8: to_csv() / write_csv() に encoding 明示
    violations: list[str] = []
    targets = {"to_csv", "write_csv"}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute) or node.func.attr not in targets:
            continue
        if not _has_kwarg(node, "encoding"):
            violations.append(
                f"[RULE-D8] {path}:{node.lineno}  "
                f"{node.func.attr}() に encoding が明示されていない (BOM 制御不可)"
            )
    return violations


def check_l1(tree: ast.AST, path: Path) -> list[str]:
    # RULE-L1: tqdm() に file=sys.stdout
    violations: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _attr_chain(node.func)
        if name != "tqdm" and not name.endswith(".tqdm"):
            continue
        ok = any(
            kw.arg == "file" and _attr_chain(kw.value) == "sys.stdout"
            for kw in node.keywords
        )
        if not ok:
            violations.append(
                f"[RULE-L1] {path}:{node.lineno}  "
                f"tqdm() に file=sys.stdout が指定されていない"
            )
    return violations


CHECKS = (check_d1, check_d3, check_d8, check_l1)


def scan_file(path: Path) -> list[str]:
    # ファイル 1 本に対し全 check を実行
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError) as e:
        return [f"[SCAN-ERROR] {path}: {e}"]
    violations: list[str] = []
    for check in CHECKS:
        violations.extend(check(tree, path))
    return violations


def iter_py_files(targets: list[Path]) -> list[Path]:
    # 対象パスから .py ファイルを再帰列挙
    files: list[Path] = []
    for t in targets:
        if t.is_file() and t.suffix == ".py":
            files.append(t)
        elif t.is_dir():
            files.extend(sorted(t.rglob("*.py")))
    return files


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(
            "usage: python tools/check_project_rules.py PATH [PATH ...]",
            file=sys.stderr,
        )
        return 2
    files = iter_py_files([Path(a) for a in argv[1:]])
    all_violations: list[str] = []
    for f in files:
        all_violations.extend(scan_file(f))
    for v in all_violations:
        print(v)
    if all_violations:
        print(f"\n{len(all_violations)} violation(s) found", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
