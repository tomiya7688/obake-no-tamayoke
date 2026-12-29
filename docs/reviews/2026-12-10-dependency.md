# 依存方向検査の作業記録

- HEAD `4bfd675`。作業対象 `tests/test_dependency_direction.py`、`docs/ENGINEERING.md` は未追跡。`git fetch --no-tags origin` は `.git/FETCH_HEAD` のアクセス拒否で失敗し、リモートの鮮度は未確認。
- Ruff 0.14.0で対象Pythonファイルのformat、format --check、checkが成功。`.venv/Scripts/python.exe -m unittest discover -s tests -q` は96件成功。別途、`Path.read_text` の模擬入力に禁止importを3形式で与え、各々が検出されることを確認。テスト中のexeビルド表示はモックであり、実ビルドではない。`.venv/Scripts/python.exe -m pytest --version` はpytest未導入を確認した。
- レビュー資料 `2026-12-10-dependency-packet.txt` のSHA256: `64F5C1AF524271FD8935764D24FD17F997D0FC95141233D9D8BAB636FB253773`。秘密・認証情報・利用者の非公開データは含めていない。
- 2026-12-10 02:41頃に `Invoke-SharedQueue.ps1 -Resource review` から `Invoke-AllReviews.ps1` を実行。結果の詳細は `build/review-dependency-20261210/evidence.md`。Luna (`gpt-6-luna` low) とOri (`nvidia/nemotron-3.5-lightning:free`) は本文を取得。ContinueはHTTP 404、Qwenは無料代替経路未設定、Antigravityは無応答、Grokはpolicy_violationでいずれも未完了。
- Lunaは動的importを検査できない点を指摘。今回の境界は静的importに限定し、設計書にその限界を明記済み。対象の2モジュールには `__import__`、`importlib`、`exec`、`eval` の使用がないことを今回の文字列検索と原文で確認。動的importの一般的な検出を保証しない。Oriから具体的な不具合の指摘はなかった。
- Jules: 接続先一覧で対象リポジトリを確認し、同じ資料を共通レビューキューへ登録。セッション作成はHTTP 400 `FAILED_PRECONDITION` で失敗し、レビュー未実施。キュー側は終了コード0を表示したが、Julesの出力に「all sessions failed to create」とあり、依頼成立とは扱わない。ログ: `E:/projects/small_projects/shared-queue/logs/20261210-024134-review-obake-no-tamayoke-jules.log`。
- Haikuは指示により対象外。今回はPR作成・更新なし。リポジトリ本体の実画面や配布exeはこの作業の検証対象に含めていない。
