# Codex 運用ルール（ローカル・高速開発優先）

このファイルは Codex 向けの作業ルール正本です。Claude 向けの設定は `CLAUDE.md` および `.claude/` に分離します。

## 開発サイクル（デフォルト）

- **「次」= まとまった成果物を1単位仕上げる**: 設計・実装・Ruff整形・関連テスト・設計書更新・コミット・`origin/main` への push まで確認なしで一気通貫で行います。
- 小出しの事務作業だけのターンを作らず、ゲーム本体・テスト・CI の実質的な前進を優先します。
- 作業後は常に `local/main` と `origin/main` を一致させます。
- 既存の重複・非効率な手順を見つけたらその場で整理します。

## 整形と検証

- Python 整形: Ruff 0.14.0（`pyproject.toml`）。変更した Python ファイルに `.venv\Scripts\python.exe -m ruff format <files>` と `--check` を実行。
- テスト: 関連テストを優先実行し、全体検証は GitHub Actions CI（`python-check`、`SDL_VIDEODRIVER=dummy`）または節目のローカル全件実行で確認。
- 素材照合: `.venv\Scripts\python.exe tools\verify_character_assets.py`（素材・ビルド変更時）。
- 純粋計算モジュール（`collision_timing.py` / `stage_progress.py` / `bullet_patterns.py`）は `main`・`character_sprites`・`pygame` に依存させない（`tests/test_dependency_direction.py` で検査）。

## 外部複数AIレビュー（必要な節目だけ）

- 通常の小さな反復ごとに外部複数AIレビューで停止しません。
- **PR作成・更新時、大きな設計変更時、またはユーザー明示時のみ**、`E:/projects/REVIEW_OPERATIONS.md` と `E:/projects/EXTRA_FREE_REVIEW.md` を実際に開いて最新方針に従い実行します。
- 秘密除外・無料固定・全レビュアー編集禁止・タイムアウト省略条件は常に守ります。
