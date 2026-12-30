# obake-no-tamayoke のハーネス・ループ・グラフ整備

AIエージェント(Claude/Codex)が安全に作業を繰り返し、結果を機械的に確かめるための最小の共通セットです。共通方針は `E:/projects/small_projects/agent-engineering/README.md`。プロジェクト固有の事情に合わせて書き換えてください。

## 1. ハーネス(環境・制約・検証)

| 項目 | 内容 |
|---|---|
| 検証コマンド | リポジトリ直下で `.venv\Scripts\python.exe -m unittest discover -s tests -v`。初回は `run.bat --dev` で環境を準備する |
| 整形 | `E:/projects/FORMATTER_OPERATIONS.md` に従う(変更ファイルだけ) |
| CI | `.github/workflows/ci.yml`（Markdown/JSON検証、Ruff整形確認、公式素材照合、`SDL_VIDEODRIVER=dummy` での unittest） |
| 危険操作の制限 | グローバルのフック(`~/.claude/hooks/guard.py`)と権限設定に従う。迂回しない |
| 重い作業 | 学習・重い推論・ビルドは共通キュー(`E:/projects/small_projects/shared-queue`)経由 |
| 秘密・個人情報 | リポジトリ・ログ・外部送信に含めない |

## 2. ループ(反復・完了条件・停止)

作業ごとに次を先に決めてから反復します。

- **完了条件:** 検証コマンドが成功し、必要な設計書が更新されている。
- **確認コマンド:** 上の検証コマンド。結果は終了コードで判定する。
- **反復上限:** 同じ失敗が2回続いたら原因を1回で特定する。3回目の同じ試行はしない。
- **停止と引き継ぎ:** 上限に達したら、現状・証拠・未完了を短く書いて人へ渡す。
- **繰り返す作業:** 2回以上やる手順はスキルかスクリプトにする。

## 3. グラフ(構造の見える化)

| 項目 | 内容 |
|---|---|
| コードグラフ | あり(.codegraph。探索はCodeGraphを先に使う) |
| 依存方向 | 下の図を正本とする。進行・衝突の計算は画面側やPygameに依存しない |
| 検査 | `tests/test_dependency_direction.py` で5つの計算/読込モジュール（`bullet_patterns.py`・`collision_timing.py`・`safe_path_stage.py`・`stage_loader.py`・`stage_progress.py`）から画面側・Pygameへの静的importを検出する |
| 知識グラフ・ワークフローグラフ | 具体的な必要(横断検索、状態分岐)が出た時だけ導入する |

## 4. 現状と次の一手

| 項目 | 状態 |
|---|---|
| 検証コマンドの実在確認 | `unittest` を使用。推定されていた `pytest` はこの仮想環境では未導入 |
| 依存方向の図 | 下記に記載 |
| 依存方向の自動検査 | 静的importを対象とするunittestを追加。動的importは対象外 |
| 時間入力の不変条件 | `Game.update` と `StageProgress.advance` は有限かつ非負の秒数だけ受け付ける。無効値は状態変更前に拒否する |

```mermaid
graph TD
    bootstrap[bootstrap.py] -->|起動| game[main.py]
    playtest[tools/playtest.py] -->|import| game
    game --> patterns[bullet_patterns.py]
    game --> safepath[safe_path_stage.py]
    loader[stage_loader.py] --> safepath
    editor[tools/stage_editor.py] --> loader
    gen[tools/generate_stages.py] --> loader
    game --> collision[collision_timing.py]
    game --> stage[stage_progress.py]
    game --> sprites[character_sprites.py]
    game --> pygame[Pygame]
    sprites --> pygame
```

矢印は利用側から利用先を示す。`bootstrap.py` から `main.py` はPythonのimportではなく子プロセスの起動。自動検査は上図全体の整合性や動的importを保証せず、2つの計算モジュールで `main`、`character_sprites`、`pygame` を静的importしない境界のみを確認する。GUI操作や配布exeの確認は別途必要。

最終確認日: 2026-12-30
