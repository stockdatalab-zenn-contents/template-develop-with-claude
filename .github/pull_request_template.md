## 概要
<!-- 変更の目的・背景を簡潔に -->

## 関連 Issue
<!-- 例: Closes #123 / Refs #456 -->

## 変更内容
- 
- 
- 

## 確認事項 / テスト
- [ ] ローカルで `pytest` 実行
- [ ] `ruff check` / `ruff format` の lint・format パス
- [ ] CI のチェックが全て成功
- [ ] ドキュメント更新（`docs/` / `README.md` / `MODIFICATION_HISTORY.md`）

## データパイプライン最重要ルール（該当する場合）
<!-- 非パイプライン PR では本セクションごと削除可 -->
- [ ] `pd.read_csv()` に `dtype=str` 指定（RULE-D1。polars 使用時は型指定方式に従う）
- [ ] パスは `get_config_parentfolder_path()` 起点の絶対パス（相対パス禁止 / RULE-C2）
- [ ] `str.contains()` に `regex=False, na=False` 指定（RULE-D3）
- [ ] CSV エンコーディング 初回 `utf-8-sig` / 追記時 `utf-8`（RULE-D8）
- [ ] config 定義値をスクリプト内で再定義しない（RULE-C1）
- [ ] ログ出力は `references/develop_rules/開発ルール_ログ出力.md` 準拠

<details>
<summary>データパイプライン詳細チェックリスト（該当する場合）</summary>

<!-- 詳細は `references/develop_rules/開発プロンプト_MVP.md` を参照 -->

### config 設計（RULE-C）
- [ ] パスが `get_config_parentfolder_path()` 起点の絶対パスで算出（C2）
- [ ] `'../data'` 等の相対パスがハードコーディングされていない（C2）
- [ ] config に定義済みの値がスクリプト内で再定義されていない（C1）

### データ加工（RULE-D）
- [ ] `pd.read_csv()` に `dtype=str` 指定（D1）
- [ ] 文字列操作の前に `pd.isna()` または `fillna('')` で NaN を処理（D2）
- [ ] `str.contains()` に `regex=False, na=False` 指定（D3）
- [ ] 複数カラム結合時に区切り文字（スペース等）が使われている（D4）
- [ ] キーワードが長い順にソートされている（D5）
- [ ] SQLite 参照接続が `mode=ro&immutable=1`（D6）
- [ ] `except: pass` が使われていない（D7）
- [ ] chunk 書き出しで `mode='w'` / `mode='a'` が正しく管理（D8）
- [ ] CSV エンコーディング 初回 `utf-8-sig` / 追記時 `utf-8`（D8）
- [ ] 結合（merge / join）前後でレコード数を検証（D9）
- [ ] 結合キー・検索対象の前後空白・全角半角が統一（D10）
- [ ] リネーム後のカラム名が期待通りか確認（D11）
- [ ] フィルタリング前後のレコード数を検証（D12）
- [ ] 集計・変換ロジックの結果を検証（D13）

### コード規約（RULE-S）
- [ ] ファイル先頭の docstring に処理概要・入力・出力を記載（S1）
- [ ] import 順序が 標準 → サードパーティ → プロジェクト内（S2）
- [ ] すべての関数に概要 1 行の docstring（S3）
- [ ] 大量データが `chunksize` で分割読み込み（S6）
- [ ] `SAMPLE_NROWS` によるデバッグモードが実装（S7）
- [ ] コメントアウトコード・未使用 import/関数が残っていない（S9）
- [ ] 同一関数が複数ファイルにコピーされていない（S10）
- [ ] コメント・docstring が実際の処理と一致（S11）
- [ ] 未定義の関数・変数を参照していない（S12）
- [ ] 定義済み定数が処理中に上書きされていない（S13）
- [ ] 空振り処理・デッド処理が残っていない（S14）

### ログ出力
- [ ] TaskLogger で開始・終了が記録（RULE-S4）
- [ ] 入力ファイルなしの場合 `logging.info` + `_task.end()` + `sys.exit(0)`（RULE-S5）
- [ ] 例外発生時に `logging.error()` でメッセージとスタックトレース記録
- [ ] `tqdm` に `file=sys.stdout` 指定（RULE-L1）
- [ ] 致命的業務エラー検知時に `sys.exit(1)` で非ゼロ終了（RULE-L2）

### 整合性・保守性
- [ ] print 文やコメントのファイル番号が実際のファイル名と一致
- [ ] 関数名・変数名に typo がない

</details>

## レビュー観点
<!-- レビュアーに特に見てほしい点 -->

## スクリーンショット / 動作確認結果

## 補足
<!-- マイグレーション、破壊的変更、設定変更などがあれば記載 -->
