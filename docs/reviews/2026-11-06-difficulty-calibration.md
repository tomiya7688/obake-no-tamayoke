# 難易度調整案の確認

- 対象 `docs/difficulty-calibration.md` SHA256 `E1F9CC6035BE40B1E2FE57A4A28C266A670E648F4E20BF086A238E9EA0BA4EA3`。レビュー資料 `build/review-difficulty-design/packet.txt` SHA256 `9F68F3EC64B202F3A92958DEA9E043BF08CD54090B2E13AADFCE74F49D315E3C`。
- 現行 `DIFFICULTY` と `fire_pattern` からPythonで弾数・速度・間隔を再計算し、資料の表を照合。READMEとAGENTSからのリンク先が存在することを確認。Markdown用formatterは未設定で自動整形は行っていない。ゲームコードは変更していないため実プレイ・ゲーム全体のテストを行った証拠ではない。
- Luna gpt-6-luna low: 現行コードとの値と仕様の整合を確認し、具体的指摘なし。
- Continue: `Invoke-FreeCliReview.ps1 -Reviewer Continue`、HTTP 404で本文なし。Grok: 同ランチャーの `-Reviewer Grok`、`policy_violation` で本文なし。結果JSONは資料と同じフォルダー。
- Qwen: 今回の `Get-ReviewClients.ps1` は旧経路無効・代替無料経路未設定と報告、未依頼。
- Antigravity、Jules、追加Ori: 前作業に対する依頼の自動承認審査が再試行禁止を理由に拒否されたため、この設計資料の依頼は行っておらず未確認。前作業のレビュー結果をこの資料のレビューとして流用していない。
- Haiku/Copilotは最新方針により依頼せず、PR作成・更新なし。未取得はレビュー成功とは扱わない。
