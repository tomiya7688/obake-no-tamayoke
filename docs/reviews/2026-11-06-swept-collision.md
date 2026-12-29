# 移動中の弾と自機の当たり判定

- `main.py` はフレーム中の弾と自機の相対移動を判定する。自機が画面端に到達する時点と保護時間の終了時点を考慮し、画面外への弾の除去前に衝突を判定する。高速弾や自機移動で端点間をすり抜けるケースを修正した。
- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py tests/test_swept_collision.py` と同対象の `ruff format --check` が成功。最終状態の当たり判定テスト10件、通常ユーザー環境の `.venv/Scripts/python.exe -m unittest discover -s tests` 全43件が成功。制限付き環境では一時ディレクトリのアクセス拒否を含む失敗が発生した。実ウィンドウでの操作・通しプレイは未実施。
- 最終SHA256: `main.py` `5CFAC2790FE5785DEBB76A7739A665B3FFA9B2E716423B8C9C8F2DCC52A7F311`、`tests/test_swept_collision.py` `C77F58BC64F7C3435E53DC6565F1B6AFDAE45213DEBEC6BF0200BC56080DD796`。

## レビュー

初回資料 `build/review-swept-collision/packet.txt` のSHA256は `1248F969D8E318C06E552461862E227E315A5D1E6408FAF1F1A2F8DB45E3F6A6`。壁際の修正後の追資料 `followup.txt` は `D3516F572A5E9CB1EF08545DB60E63E2982A7E574CC25A7DF3B161DD47DC543D`。結果JSONは同ディレクトリ。共通CLIは `Invoke-FreeCliReview.ps1 -Reviewer <名前> -InputFile <資料> -OutputFile <結果> -PublicPacketConfirmed`、Oriは `Invoke-ExtraFreeReview.ps1` を使用。編集・状態変更・追加エージェントは禁止した。

| レビュアー | 結果 |
| --- | --- |
| Luna gpt-6-luna low | 初回資料と追資料を専用エージェントで確認、指摘なし。追資料の範囲であり、実画面の検証ではない。 |
| Antigravity gemini-3.8-flash-low | 初回 `Antigravity.json` の壁到達時の指摘を修正。`Antigravity-followup.json` の壁で停止中・斜め移動に関する懸念は、各軸をクランプした区間経路と追加テストで確認した。 |
| Jules 既定無料モデル | `jules new --repo tomiya7688/obake-no-tamayoke` で初回資料の依頼を受付、session `17505794869367628866`。2026-11-06 22:05 JST頃の確認では Planning、レビュー本文未取得。修正後資料のレビューではない。 |
| Continue poolside/laguna-s-2.1:free | 2026-11-06 21:53 JST、HTTP 404、本文なし。 |
| Qwen Code | 今回の `Get-ReviewClients.ps1` は旧経路無効、代替無料経路未設定と報告。未依頼。 |
| Grok grok-4.7 | 2026-11-06 21:54 JST、`policy_violation` で終了、本文なし。 |
| 追加 Ori nemotron free | 2026-11-06 21:54 JST、応答期限切れ、本文なし。 |

未応答・未取得をレビュー成功とは扱わない。PR作成・更新なし。HaikuとCopilotは最新方針により依頼しない。

## 配布物

既存のWindows実行ファイルは今回の変更を含まない。先行作業で `run.bat --build` の通常ユーザー権限への自動承認審査が2回期限切れとなり、ビルドは開始されていない。
