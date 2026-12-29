# ポーズ操作の案内

ゲーム画面の操作案内に `P: ポーズ` を追加した。Pによる一時停止・再開の動作は変更していない。Lunaの指摘を受け、一時停止中にも背景の案内が残る点を考慮して「P: 一時停止」から修正した。

- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py` と `format --check main.py` 成功。操作テスト `python -m unittest discover -s tests -p test_game_controls.py` は4件成功。最終文言の修正は表示文字列のみ。
- SDL dummyの画面をPNGに描画して目視。今回のフォントでは案内の幅227px、使用可能幅255px。実ウィンドウや他フォントでの表示・操作は未確認。
- 資料 `build/review-pause-hint/packet.txt` SHA256 `C5B1B30637BB9AF4CECB5BADB3FA7F636CD502C6BE5426F4571D0A0122C07713`。最終 `main.py` SHA256 `E8438F7F8108939D0A30D6A8B5B874A4603D4CAB778C886B60EFAB97FD29DD1F`。
- Luna gpt-6-luna low: 変更前の案内が一時停止中の再開案内と食い違うと指摘。文言を修正し、再確認で解消を確認。
- Antigravity: `Invoke-FreeCliReview.ps1 -Reviewer Antigravity`、応答なしで期限切れ。Continue: 同ランチャーの `-Reviewer Continue`、HTTP 404で本文なし。Grok: 同ランチャーの `-Reviewer Grok`、`policy_violation` で本文なし。追加Ori: `Invoke-ExtraFreeReview.ps1 -Reviewer Ori`、入力待ち期限切れ。各JSONを資料と同じフォルダーに保存。
- Qwen: 今回の `Get-ReviewClients.ps1` は旧経路無効・代替無料経路未設定と報告、未依頼。Jules: 先行依頼が未完了という理由で直前の新規依頼が自動承認審査に拒否されており、今回の依頼は未実施。今回の確認ではCLIと一時配置先は存在したが、認証・通信やレビュー本文は確認できていない。
- Haiku/Copilotは最新方針により依頼せず、PR作成・更新なし。レビュー未取得は成功と扱わない。既存のWindows実行ファイルには本変更を含まない。
