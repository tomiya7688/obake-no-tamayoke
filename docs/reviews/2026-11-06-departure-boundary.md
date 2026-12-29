# ボス退場時刻と被弾

退場完了をまたぐフレームの先頭で弾が消え、退場前に当たる弾も見逃していた。中ボス・ラストボスとも、退場時刻まで弾と自機を進めて衝突を判定し、被弾後に生存していれば退場遷移する。次のボスがある場合は残り時間も進める。退場後に到達する弾は消える。最終ボスへの移行時に残機が尽きた場合はゲームオーバーを優先し、クリアやExtra解放を行わない。

- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py tests/test_stage_progress.py` と同対象の `format --check` 成功。
- `.venv/Scripts/python.exe -m unittest discover -s tests -p test_stage_progress.py` 15件成功。通常ユーザー環境で全46件成功。実ウィンドウでの操作は未実施。
- レビュー資料 `build/review-departure-boundary/packet.txt` SHA256 `D885DD4FB89E17B481C3BE942F60432FFFCD43468C842093DA3C2A50406EC7C3`。初回資料は文字数上限超過で送信前に拒否され、短縮した。
- Luna gpt-6-luna low: 最初にゲームオーバーが上書きされると指摘、早期returnを再確認して撤回。他に具体的な指摘なし。
- Antigravity / Ori: 上限超過を修正した依頼の起動は、自動承認審査が再試行禁止に抵触するとして拒否。本文は未取得。
- Continue: `Invoke-FreeCliReview.ps1 -Reviewer Continue` はHTTP 404で本文なし。Grok: 同ランチャーの `-Reviewer Grok` は `policy_violation` で本文なし。各JSONは資料と同じフォルダーに保存。
- Qwen: 今回の `Get-ReviewClients.ps1` は旧経路無効・代替無料経路未設定と報告。未依頼。
- Jules: 新規依頼の起動は、先行する別資料の依頼が未完了という理由で自動承認審査が拒否。今回の資料のレビュー本文は未取得。
- Haiku/Copilotは最新方針により依頼せず、PR作成・更新なし。未取得や拒否をレビュー成功とは扱わない。

前回のWindows実行ファイルは本修正を含まない。実ウィンドウのキャプチャと通しプレイ、配布ビルドは未検証。
