"""tools/check_project_rules.py のスモークテスト

各 MUST ルールについて、違反コード・準拠コードの両方で終了コードを確認。
"""

from __future__ import annotations

import subprocess
import sys
import textwrap
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check_project_rules.py"


def _run(tmp_path: Path, code: str) -> subprocess.CompletedProcess[str]:
    # 一時ファイルにコードを書き出し、スクリプトを実行
    target = tmp_path / "sample.py"
    target.write_text(textwrap.dedent(code).lstrip(), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(target)],
        capture_output=True,
        text=True,
        check=False,
    )


# ----- RULE-D1 -----
def test_d1_violation(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        import pandas as pd
        df = pd.read_csv("x.csv")
        """,
    )
    assert result.returncode == 1
    assert "RULE-D1" in result.stdout


def test_d1_ok(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        import pandas as pd
        df = pd.read_csv("x.csv", dtype=str)
        """,
    )
    assert result.returncode == 0


# ----- RULE-D3 -----
def test_d3_violation(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        s.str.contains("abc")
        """,
    )
    assert result.returncode == 1
    assert "RULE-D3" in result.stdout


def test_d3_ok(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        s.str.contains("abc", regex=False, na=False)
        """,
    )
    assert result.returncode == 0


# ----- RULE-D8 -----
def test_d8_violation(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        df.to_csv("x.csv")
        """,
    )
    assert result.returncode == 1
    assert "RULE-D8" in result.stdout


def test_d8_ok(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        df.to_csv("x.csv", encoding="utf-8-sig")
        """,
    )
    assert result.returncode == 0


# ----- RULE-L1 -----
def test_l1_violation(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        from tqdm import tqdm
        for x in tqdm(range(10)):
            pass
        """,
    )
    assert result.returncode == 1
    assert "RULE-L1" in result.stdout


def test_l1_ok(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        import sys
        from tqdm import tqdm
        for x in tqdm(range(10), file=sys.stdout):
            pass
        """,
    )
    assert result.returncode == 0


# ----- 全ルール準拠 -----
def test_clean_code_passes(tmp_path: Path) -> None:
    result = _run(
        tmp_path,
        """
        def add(a: int, b: int) -> int:
            return a + b
        """,
    )
    assert result.returncode == 0


# ----- 引数なし -----
def test_no_args_returns_2() -> None:
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2
