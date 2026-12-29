# 低速移動中の判定表示のレビュー記録

- 対象: `main.py`、`tests/test_game_controls.py`、`README.md`。HEAD `4bfd675`、対象は未追跡。資料 `2026-11-08-focus-indicator-packet.txt` のSHA256 `7c709e95ef4110028c6f1ee8a768f2b3277aa9a1239ceb79b241a2203856e394`。レビュー後にテスト1件を追加したため、この資料には含まれない。
- Ruff 0.14.0で対象Pythonファイルのformat・format --check・check成功。操作9件、弾衝突11件、アイテム衝突9件が成功。レビュー後に右Shiftと一時停止のテストを追加し、再整形・再チェックと操作10件を再実行して成功。全体テスト、実画面の見やすさ、配布exe再ビルドは今回未確認。
- 自己レビュー: 従来の弾側半径 `19 - 3 = 16` とアイテム側半径19をそれぞれ定数にし、判定の値を維持。円は弾側だけを示すとREADMEに記載。
- Luna: 資料をレビューし、アイテム側の判定との区別と右Shift・一時停止のテストを指摘。READMEの区別を確認し、テストを追加。追加テストの再レビューは会話内で確認する。
- Antigravity、Continue、Grok: `Invoke-FreeCliReview.ps1 -Reviewer <名前> -InputFile <資料> -OutputFile <結果> -PublicPacketConfirmed` を各1回実行。共通 `E:/projects/.review-work/runs/` の作成がアクセス拒否で依頼不成立。
- Qwen: `Get-ReviewClients.ps1` で無料の代替経路が未設定と検出、未依頼。
- Ori: `Invoke-ExtraFreeReview.ps1 -Reviewer Ori -InputFile <資料> -OutputFile <結果> -PublicPacketConfirmed` を1回実行。共通 `E:/projects/.review-work/extra-free/` への書込がアクセス拒否で依頼不成立。
- Jules: 今回未依頼。以前の未完了セッションに関する自動承認審査の拒否があるが、今回の可用性は未確認。
- Haiku・Copilotは最新方針で対象外。PRは作成・更新していない。
