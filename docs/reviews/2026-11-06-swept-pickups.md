# 移動中のアイテム取得

自機とアイテムがフレーム途中に接触しても、両端の距離だけでは取得できない場合を再現し、移動区間の相対軌道で判定するよう変更。画面端の経路は弾の判定と同じ分割を使う。既存の処理順として弾を先に判定し、生存していればアイテムを取得する。

- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py tests/test_swept_pickups.py`、同対象の `format --check` 成功。通常ユーザー環境で全49件成功後、致命傷と果物が同時のテストを追加し、最終状態の対象テスト4件が成功。実ウィンドウでの操作・通しプレイは未実施。
- 最終SHA256: `main.py` `58A236CB95F9DFFB023EC52F1B0BD6BDA1843ABF83763E7736B2D54BFC85683B`、`tests/test_swept_pickups.py` `862246935D05112639181EA1332D1A26DBD7F1B7E466050400CB4BDC90B4625E`。
- 初回レビュー資料 `build/review-swept-pickups/packet.txt` SHA256 `D2B9DEFEC5DD4AC439BBA0AA49ED269328110CC65901B13AD007A5F60444DAD6`。致命傷と果物のテストはレビュー後に追加、ゲームコードは変更していない。
- Luna gpt-6-luna low: 対象コードに具体的な不具合なし。
- Antigravity: `Invoke-FreeCliReview.ps1 -Reviewer Antigravity` で回答あり。壁際経路への懸念は各軸の到達時刻で区間を分割しクランプしている原文および既存の壁際テストと照合。複数アイテム・弾とアイテムの順序の懸念は、従来の弾優先・全アイテム取得を維持しREADMEに明記。残機0なら取得前にゲームオーバーとなることを追加テストで確認。無敵切れの時刻が区間終端と一致する場合は、その時点の重なりを検査するため、長さ0の区間が必要。
- Continue: 同ランチャーの `-Reviewer Continue` はHTTP 404、Grokは `policy_violation`。追加Oriは `Invoke-ExtraFreeReview.ps1 -Reviewer Ori` で応答期限切れ。各結果JSONは資料と同じフォルダー。
- Qwen: 今回の `Get-ReviewClients.ps1` は旧経路無効・代替無料経路未設定、未依頼。Jules: 先行する別作業の新規依頼が未完了セッションを理由に自動承認審査で拒否されたため、今回は未依頼。
- Haiku/Copilotは最新方針により依頼せず、PR作成・更新なし。未取得は成功と扱わない。既存Windows実行ファイルは本修正を含まない。
