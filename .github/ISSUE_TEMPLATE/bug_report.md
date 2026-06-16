---
name: Bug report
about: バグ・不具合の報告
title: "[Bug] "
labels: ["bug"]
assignees: []
---

## 概要
<!-- バグの概要を 1〜2 行で -->

## 再現手順
1.
2.
3.

## 期待動作
<!-- 本来期待する挙動 -->

## 実際の動作
<!-- 実際に発生した挙動・エラーメッセージ -->

## 環境
- OS:
- Python:
- パッケージバージョン:
- ブランチ / コミット:

## ログ・スクリーンショット
<!-- スタックトレース、ログ抜粋など -->

<details>
<summary>パイプライン実行コンテキスト（該当する場合）</summary>

<!--
`開発ルール_ログ出力.md` に準拠したパイプラインで発生した不具合の場合、以下を記載すること。
該当しない場合は本セクションごと削除可。
ログファイルは GitHub Issue にドラッグ&ドロップで添付可（数 MB 超は zip 推奨）。
-->

### 実行コンテキスト
- timestamp（`yyyymmddThhmmss`）:
- VERIFICATION_FLAG: <!-- 0=本番 / 1=検証全行 / 2=検証先頭数行 -->
- env: <!-- 実行カーネル名 -->
- run_id: <!-- 3 桁の通し番号 -->

### 添付ログ（`log/yyyymmdd/` 配下）
- [ ] `{timestamp}_{VERIFICATION_FLAG}_{env}_{run_id}_run.log`（メイン）
- [ ] `{timestamp}_{VERIFICATION_FLAG}_{env}_{run_id}_run_error.log`（ERROR 以上）
- [ ] `{timestamp}_{VERIFICATION_FLAG}_{env}_{run_id}_run_summary.json`（サマリ）
- [ ] `log/yyyymmdd/tasks/{task_name}.log`（該当 Task のみ）
- [ ] `log/yyyymmdd/workers/{task_name}_w{worker_id}_pid{pid}.log`（並列処理時のみ）

</details>

## 補足
<!-- 関連 Issue / 想定原因 / 暫定対応など -->

---
Claude Code に原因調査・修正 PR を依頼する場合、本文末尾に `@claude` を付与。
