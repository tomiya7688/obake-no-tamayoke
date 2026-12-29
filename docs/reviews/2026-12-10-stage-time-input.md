# 進行時間入力の検証

`Game.update` と `StageProgress.advance` の時間入力条件を揃えた。`StageProgress.advance` は負数だけでなく NaN と正負の無限大も、状態を変更する前に `ValueError` で拒否する。進行モデルの入口で無効な時間を拒否するため、NaN が通常の「進行なし」に見えたり、無限大で即座に完了したりしない。

## 検証

- Ruff 0.14.0: `.venv\Scripts\python.exe -m ruff format stage_progress.py tests/test_stage_progress.py` は2ファイル変更なし。`ruff check` 成功。
- 対象: `.venv\Scripts\python.exe -m unittest discover -s tests -p test_stage_progress.py -q`、15件成功。
- 全体: `.venv\Scripts\python.exe -m unittest discover -s tests -q`、通常権限の実行で96件成功。sandbox内の最初の実行は一時ディレクトリACLにより失敗したため、承認された通常実行経路で同じコマンドを1回実行した。
- 全体テスト出力にある `Build complete` はテストのモック出力であり、配布ビルドの検証ではない。

## レビュー

公開資料 SHA256: `CDB1D13F0C362BF6232C14BCCAEC2D433B0F900891AC60A9025B80CAF0625AE4`。依頼・結果の主記録は [evidence.md](evidence.md)。

- Luna (`gpt-6-luna`, low): 返答あり。提示差分に新たな欠陥なし。型の扱いと周辺呼び出しは資料外のため未確認。
- Ori (`nvidia/nemotron-3.5-lightning:free`): 返答あり。今回修正済みの NaN/∞ 不一致を指摘。別の未修正事項なし。
- Continue (`poolside/laguna-s-2.1:free`): 今回の実行でHTTP 404、返答なし。再試行なし。
- Qwen: 指定の非OpenRouter無料経路が未設定と今回のクライアント検出で判明。送信なし。
- Antigravity (`gemini-3.8-flash-low`): 今回の実行でストリーム状態 `failed`。返答なし、再試行なし。
- Grok (`grok-4.7`, low): 今回の実行で `policy_violation`。安全検査により中断、返答なし、再試行なし。
- Jules: 正しい `tomiya7688/obake-no-tamayoke` を指定し、プロキシ変数を除去した共有キュー実行でも API 400 `FAILED_PRECONDITION` で依頼失敗。セッション未作成、レビュー本文なし、再試行なし。共有キューの実行ログ: `E:/projects/small_projects/shared-queue/logs/20261210-030000-review-obake-no-tamayoke.log`。

## 残る確認範囲

この作業ではUI操作、配布exe、実ビルドを確認していない。変更は時間値の入力検証のみで、いずれも今回の変更の受け入れ条件ではない。
