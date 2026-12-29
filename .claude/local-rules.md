# Claude ローカル運用ルール（高速開発優先）

このファイルは Claude をローカル環境（Windows / Eドライブ）で主担当として使う場合の補足です。共通・クラウド向けのルールは [../CLAUDE.md](../CLAUDE.md) にあり、Codex 向けルールは `.codex/` に分離しています。

- 通常の小さな反復ごとに外部複数AIレビューで止めず、設計→実装→整形→テスト→コミット/push まで一気に進めます。
- 外部複数AIレビューは **PR作成・更新時、大きな設計変更時、またはユーザー明示時のみ**、`E:/projects/REVIEW_OPERATIONS.md` と `E:/projects/EXTRA_FREE_REVIEW.md` を実際に開いて最新方針に従います（旧ルールの重複コピーは置きません）。
- Haiku へのレビュー依頼は停止中（Claude を主担当とする作業自体は制限しません）。
- フォーマッター手順は `E:/projects/FORMATTER_OPERATIONS.md` を参照します。
