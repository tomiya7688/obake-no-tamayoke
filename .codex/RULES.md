# Codex 運用ルール（ローカル）

このファイルは Codex 向けの作業ルールをまとめた正本です。Claude 向けの設定は `CLAUDE.md` および `.claude/` に置いてあり、相互に混ぜません。

## 進め方

- 「次」と言われたら、現在の目標に沿う設計・実装・テスト・設計書更新・コミット・`origin/main` 反映まで確認なしで進めます。
- 手順やルールに無駄や重複があればその都度整理します。
- 作業後は `main` へ統合し、`local/main` と `origin/main` を最新に保ちます。

## 整形と検証

- Python 整形: Ruff 0.14.0（設定は `pyproject.toml`）。変更したファイルに対して `.venv\Scripts\python.exe -m ruff format <files>` と `--check` を実行します。詳細は `E:/projects/FORMATTER_OPERATIONS.md`。
- テスト: `.venv\Scripts\python.exe -m unittest discover -s tests -v`
- 素材照合: `.venv\Scripts\python.exe tools\verify_character_assets.py`
- 依存方向の境界（`collision_timing.py` / `stage_progress.py` は `main`・`character_sprites`・`pygame` を静的 import しない）は `tests/test_dependency_direction.py` で検査します。

## レビュー手順（外部正本を参照）

- 複数AIレビュー・PRレビューの最新方針・起動方法・省略条件・秘密除外・編集禁止は、作業開始時と完了報告前に必ず `E:/projects/REVIEW_OPERATIONS.md` と `E:/projects/EXTRA_FREE_REVIEW.md` を実際に開いて確認します。このファイルに旧ルールを重複コピーしません。
- 共通クライアント確認: `& 'E:/projects/.review-tools/Get-ReviewClients.ps1'`
- 現行要点（正本は上記2ファイル）:
  - Haiku レビューは停止中（利用枠節約のため依頼・証跡不要）。
  - Copilot は作業レビュー対象外（PR時のみ正本に従う）。
  - 残る対象クライアント・無料固定・秘密除外・全レビュアー編集禁止・タイムアウト省略条件は正本に従う。
