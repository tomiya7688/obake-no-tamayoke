# フォーカス喪失時の一時停止

- 対象: `main.py`、`tests/test_game_controls.py`、`README.md`。HEAD `4bfd675`。対象ファイルはいずれも作業前から未追跡で、リモート更新確認の `git fetch --no-tags origin` は `.git/FETCH_HEAD` のアクセス拒否により失敗した。
- レビュー資料: `2026-11-08-focus-pause-packet.txt`、SHA256 `0a852b59334760a1ff2f4b4c2102d4fbce7db308e781f88c5d89757480e3bd9c`。レビュー用資料から秘密・認証情報・利用者の非公開データを除外した。
- Ruff 0.14.0で `main.py tests/test_game_controls.py` のformat、format --check、check成功。操作テスト11件とステージ進行テスト15件が成功。フォーカス喪失と最小化後のPキー、復元とフォーカス取得の両順序を確認。Pygame dummyドライバーによる試験であり、実Windowsのイベント順序は未確認。
- 2026-11-08: `Invoke-SharedQueue.ps1 -Resource review` で `Invoke-AllReviews.ps1` を包み、資料SHA256をキーに1回起動した。キュー登録先 `E:/projects/small_projects/shared-queue/queues/review/` への書き込みがアクセス拒否となり、キューに登録されず、Luna・Antigravity・Continue・Qwen・Grok・Oriのレビューは未実施。結果ファイルなし。
- Jules: 今回未依頼。共通一括ランチャーのJules経路はプロキシ環境変数を除去する実装で、この実行環境のネットワーク制約に従う安全な経路を確認できなかった。過去の自動承認審査による拒否もあり、未実施。
- Haiku・Copilotは最新方針で対象外。PRは作成・更新していない。
- 過去の `2026-11-08-slow-movement.md` と `2026-11-08-focus-indicator.md` に記した直接ランチャー起動は、共通レビューキュー経由ではなかった。キューに登録した証拠にはならず、共通キュー必須の手順を満たしていなかった。
