# tools/

開発者・CI のみが直接実行する補助スクリプトの置き場。
出荷物（`app/`）には同梱しない。

## スクリプト一覧
| ファイル                          | 用途                                                | 実行コマンド                                       |
| ----------------------------- | ------------------------------------------------- | -------------------------------------------- |
| `check_project_rules.py`      | プロジェクト固有 MUST ルール（D1 / D3 / D8 / L1）の AST 検査 | `python tools/check_project_rules.py app`    |
| `check_project_rules_test.py` | 上記の co-locate テスト                                 | `pytest tools/check_project_rules_test.py`   |
| `setup_db.py`                 | DB 構成を選択して `_template/variants/<dialect>/` を ROOT に展開（1 回限り実行） | `python tools/setup_db.py --db <dialect>`  |
| `setup_rules.py`              | 開発ルール集プリセットを ROOT に展開（1 回限り実行）                  | `python tools/setup_rules.py --preset <name>` |

## 配置方針
- 出荷対象（`app/`）に同梱しない
- 実行時には呼ばれない補助スクリプトのみ
- `pyproject.toml` の `[tool.setuptools.packages.find]` 探索範囲外
- mypy / coverage の対象外（`exclude` / `omit` に明記）
- ruff（lint / format）の対象には含める（dev ツールも品質維持）
- **テストは co-locate**（同ディレクトリに `<name>_test.py` 命名で配置、AGENTS.md 規約準拠）

## テスト配置ルール
| 種別                    | 配置先                                        | 命名規則                  |
| --------------------- | ------------------------------------------ | --------------------- |
| アプリ本体のテスト             | `tests/` 配下（ミラー構造）                          | `test_<name>.py`      |
| 補助スクリプトのテスト           | **同ディレクトリ内に co-locate**                    | `<name>_test.py`      |

理由:
- アルファベット順で実装ファイル直下に test ファイルが並ぶ（`check_project_rules.py` の次に `check_project_rules_test.py`）
- 補助スクリプトの自己完結性が高まる（テストと実装の往復不要）
- アプリ本体（出荷対象）とは責務が異なるため命名規則も分離

`pyproject.toml` の pytest 設定:
```toml
testpaths = ["tests", "tools"]
python_files = ["test_*.py", "*_test.py"]
```

## 追加時のチェックリスト
- [ ] ファイル名は `<動詞>_<対象>.py`
- [ ] 冒頭 docstring に「対応ルール ID」「実行コマンド」「終了コード」を記載
- [ ] `tools/<script>_test.py` にスモークテストを co-locate
- [ ] `docs/specification/tools/<script>.py.md` に仕様書追加
- [ ] 本 README の「スクリプト一覧」表を更新

## 関連
- 配置方針の詳細: `docs/overview/20260614_2034_develop_rules_consistency_audit.md`
- 仕様書: `docs/specification/tools/`
- AGENTS.md「配置ルール」セクション
