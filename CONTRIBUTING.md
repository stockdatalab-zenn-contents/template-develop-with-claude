# Contributing Guide

本リポジトリへの貢献ルール。

## 開発の進め方
1. Issue を作成（テンプレ: `feature_request` / `bug_report` / `task`）
2. ブランチを切って実装
3. ローカルで lint・format・テスト実施
4. PR を作成し、テンプレに従って記載
5. CI 通過とレビュー承認をもって `main` にマージ

## ブランチ運用
本プロジェクトは **3 本固定** のブランチ構成。

| ブランチ            | 用途                                          |
| --------------- | ------------------------------------------- |
| `main`          | 保護ブランチ。PR マージ以外の更新禁止                        |
| `feature/human` | 人間が実装する作業ブランチ。全作業種別（feat/fix/docs/chore 等）を集約 |
| `feature/ai`    | Claude Code が実装する作業ブランチ。全作業種別を集約            |

### 運用ルール
- 作業ごとのブランチ派生（`feature/human-xxx` 等）は作らない。同一ブランチで連続作業
- PR マージ後もブランチは削除せず再利用
- 作業種別（feat/fix/docs/chore/refactor）は PR タイトルのプレフィクスで識別
- `feature/human` ↔ `feature/ai` 間で直接マージしない。必ず `main` 経由で同期
- 例外として Dependabot が生成する `dependabot/*` のみ自動生成ブランチとして許容

## コミットメッセージ
[Conventional Commits](https://www.conventionalcommits.org/ja/v1.0.0/) 形式を推奨。

```
<type>(<scope>): <subject>

<body>
```

例:
- `feat(api): ユーザ取得エンドポイント追加`
- `fix(parser): 空入力で例外発生する不具合を修正`
- `docs(readme): セットアップ手順更新`

## コードスタイル
- フォーマッタ: `ruff format`（black 互換）
- リンタ: `ruff`
- 型検査: `mypy`
- 設定は `pyproject.toml` に集約

## テスト
- `tests/` 配下に配置
- `pytest -q` がローカルで通ること
- 新規機能には対応するテスト追加が必須

## ドキュメント
- コード変更時は `docs/specification/` の対応ファイルも更新
- 修正履歴を `MODIFICATION_HISTORY.md` に追記
- 重大な意思決定の前後で commit・push の上、`DECISION_LOG.md` に追記

## PR レビュー
- `CODEOWNERS` の指定者がレビュー
- `@claude` メンションで Claude Code レビューを依頼可能
- レビュー指摘は次の commit で対応、対応済みコメントを返信

