# `_template/`（メタテンプレ専用領域）

本ディレクトリは **テンプレ初期化スクリプト（`tools/setup_db.py` / `tools/setup_rules.py`）専用** の中間資材置場。
両 setup 実行後に **削除される**（`--keep-variants` / `--keep` 指定時は残置）。
利用者は通常編集不要。

---

## 構成

```
_template/
├── common/                # 全 dialect 共通の追加ファイル
│   ├── app/source/sql/    # SQL 配置先（空ディレクトリ）
│   ├── tests/fixtures/sql/
│   ├── migrations/
│   ├── tools/sql_*.py     # Claude SQL 検証ツール
│   └── docs/overview/sql_check_workflow.md
│
├── variants/              # dialect 別差分ファイル
│   ├── sqlite/            # SQLite 用 pyproject / ci / sql-check / .env / dialect_notes
│   ├── db2/               # IBM DB2 用
│   └── mssql/             # Microsoft SQL Server 用
│
└── rules_presets/         # 開発ルール集プリセット
    ├── data_pipeline/     # データ加工パイプライン向けサンプル 6 ファイル
    └── blank/             # 白紙（README のみ）
```

---

## setup_db.py（DB 構成切替）

`python tools/setup_db.py --db <dialect>` 実行時:
1. `common/` 配下を ROOT に展開
2. `variants/<dialect>/` 配下を ROOT に上書きコピー
3. `variants/<dialect>/.gitignore.fragment` を `.gitignore` に追記
4. `.template-config.toml` に `db = "<dialect>"` を記録
5. `common/` と `variants/` を削除
6. `rules_presets/` が残っていなければ `_template/` 自体も削除
7. `tools/setup_db.py` 自身も削除（`--keep-script` で抑止可）

`--no-db` 実行時:
- `common/` 配下のうち SQL 関連ファイルは展開しない
- `variants/` は使用せず削除（`--keep-variants` で残置可）
- `.template-config.toml` に `db = "none"` または `"pending"` を記録

### 対応 dialect
| dialect  | 用途                | sqlfluff dialect | OS ドライバ要件             |
| -------- | ----------------- | ---------------- | --------------------- |
| `sqlite` | 開発・テスト・組込           | `sqlite`         | 不要                    |
| `db2`    | IBM Db2（業務系参照）       | `db2`            | DB2 CLI Driver        |
| `mssql`  | Microsoft SQL Server | `tsql`           | ODBC Driver 18        |

---

## setup_rules.py（開発ルール集プリセット適用）

`python tools/setup_rules.py --preset <name>` 実行時:
1. `rules_presets/<preset>/` 配下を ROOT に上書きコピー
2. `.template-config.toml` に `rules_preset = "<name>"` を追記
3. `rules_presets/` を削除（`--keep` で抑止可）
4. `common/` / `variants/` が残っていなければ `_template/` 自体も削除

### 対応プリセット
| プリセット            | 用途                                          | 展開後ファイル                                                |
| ---------------- | ------------------------------------------- | ------------------------------------------------------ |
| `data_pipeline` | pandas / polars 等のデータ加工パイプライン                | `references/develop_rules/` 配下に 6 ファイル              |
| `blank`         | 白紙（プロジェクト固有ルールを自前構築）                       | `references/develop_rules/README.md` のみ                  |

### data_pipeline プリセット（サンプル）の内訳
| ファイル                       | 内容                                  |
| -------------------------- | ----------------------------------- |
| `開発ルール_コード規約.md`           | ファイル構成・命名・docstring・例外処理等の基本方針      |
| `開発ルール_config設計.md`        | 設定値・パス・機密情報の管理方針                    |
| `開発ルール_データ加工.md`           | pandas / polars のデータ処理指針              |
| `開発ルール_テスト.md`             | pytest 配置・カバレッジ・データ加工特有検証             |
| `開発ルール_ログ出力.md`            | logging 利用方針・ログレベル・機密情報除外             |
| `開発プロンプト_MVP.md`           | Claude / AI 依頼時のプロンプトテンプレ             |

**サンプルは初期スタートとしての提供**。プロジェクトに応じてカスタマイズを推奨:
- 不要なルールファイルを削除
- プロジェクト固有用語を追記
- チームで合意した規約で上書き
- 業務固有データ仕様は別ファイル（`docs/specification/data_schema.md` 等）に分離

---

## 新しいプリセット / variant の追加方法

### 新しい DB dialect を追加する
1. `_template/variants/<新 dialect>/` を作成し以下を配置:
   ```
   variants/<dialect>/
   ├── pyproject.toml
   ├── .github/workflows/ci.yml
   ├── .github/workflows/sql-check.yml
   ├── .env.example
   ├── .gitignore.fragment
   └── docs/overview/dialect_notes.md
   ```
2. `tools/setup_db.py` の `DIALECTS` 定数に追加

### 新しい rules プリセットを追加する
1. `_template/rules_presets/<新 preset>/` を作成し以下を配置:
   ```
   rules_presets/<preset>/
   └── references/
       └── develop_rules/
           └── 開発ルール_*.md
   ```
2. `tools/setup_rules.py` の `PRESETS` 定数に追加

---

## 関連
- `tools/setup_db.py` / `tools/setup_rules.py`: 実行スクリプト
- `docs/overview/20260615_1300_sql_support_proposal.md`: SQL レイヤー設計提案
- `README.md`（ルート）: 利用者向け案内

## 編集時の注意
- ファイル追加・変更は ROOT 直接ではなく **このディレクトリ配下** に行う
- ROOT 直下の `pyproject.toml` / `ci.yml` 等は **setup により上書きされる前提**
- 新しい dialect / preset 追加時は `tools/setup_*.py` の対応定数を必ず同期
