---
name: Pipeline task
about: データ加工パイプラインの実装・改修依頼（MVP プロンプト準拠）
title: "[Pipeline] "
labels: ["enhancement", "pipeline"]
assignees: []
---

<!--
本テンプレートは `references/develop_rules/開発プロンプト_MVP.md` 準拠の
データ加工パイプライン実装依頼用。
非パイプライン案件は `feature_request.md` / `task.md` を使用。
-->

## ファイル名
<!-- 例: 01_extract_user_records.py -->
`<NN>_<処理名>.py`

## 処理概要
<!-- やりたいことを 1〜3 行で記述 -->

## 入力
- ファイル: <!-- パス -->
- 形式: <!-- CSV / SQLite / Parquet 等 -->
- 使用する config: <!-- クラス名（例: common_config_01） -->

## 出力
- ファイル: <!-- パス -->
- 形式: <!-- CSV / SQLite / Parquet 等 -->
- 追加カラム: <!-- カラム名一覧（該当する場合） -->

## 技術要件
- [ ] パスは config の `get_config_parentfolder_path()` 起点で算出（相対パス禁止 / RULE-C2）
- [ ] `pd.read_csv()` に `dtype=str` を指定（RULE-D1。polars 使用時は型指定方式に従う）
- [ ] `chunksize` で分割読み込み（`config_cmn.CHUNK_SIZE1`）
- [ ] `tqdm` で進捗表示（必ず `file=sys.stdout` を指定 / RULE-L1）
- [ ] CSV 出力は初回 `utf-8-sig`、追記時 `utf-8`（RULE-D8）
- [ ] `SAMPLE_NROWS` 対応（None でなければ先頭 N 行のみ処理）
- [ ] TaskLogger で開始・終了を記録（RULE-S4）
- [ ] 入力ファイルなしの場合は `logging.info` + `_task.end()` + `sys.exit(0)` で正常終了（RULE-S5）
- [ ] 致命的業務エラー（必須カラム不在等）検知時は `sys.exit(1)` で非ゼロ終了（RULE-L2）

## 受入条件
- [ ] 上記技術要件を全て満たす
- [ ] `tools/check_project_rules.py` が違反 0 で通る
- [ ] `pytest` グリーン
- [ ] CI（`ci.yml`）グリーン
- [ ] `docs/specification/app/source/<NN>_<処理名>.py.md` を新規作成
- [ ] `MODIFICATION_HISTORY.md` に追記

## 参考
- ルールファイル: `references/develop_rules/開発ルール_config設計.md` / `開発ルール_データ加工.md` / `開発ルール_コード規約.md` / `開発ルール_ログ出力.md`
- 参考コード: `開発ルール_コード規約.md` 末尾「付録: 完成コーディング例」

---
Claude Code に実装を依頼する場合、本文末尾に `@claude` を付与。
