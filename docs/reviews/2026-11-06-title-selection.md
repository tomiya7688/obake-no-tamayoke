# タイトルの選択表示

- ローカルHEAD `4bfd67579d5c3f3a3dae180704ad7268585135ca`、fetch後のorigin/main `247661539fa873bbe7a27910cc5b0949e69e28d9`。worktreeはEドライブの既存checkoutのみ。未追跡実装を維持し、stage・commit・pushなし。
- `main.py` はタイトルの上下キーで実際に選択中の通常難易度またはExtraを「ステージ」に一行表示する。Extra選択時に前回の通常難易度を同時に表示しない。選択順序・開始処理・弾幕は変更なし。READMEの操作表を実際の一列の選択に合わせた。
- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py tests/test_title_selection.py`、同じ対象に `format --check` 成功。`.venv/Scripts/python.exe -m unittest discover -s tests -v` は通常ユーザー権限で33件成功。未解放時の両端、解放後の循環、Extra表示と開始を合成キーイベントで検証。SDL dummyの `build/title-extra.png` を目視。物理キー・実GUI・通しプレイ・CIは未検証。
- 最終SHA256: `main.py` `7237437DE27A0F88EABE29AB361D5B86172286D38776145B0BB07CB142114F7E`、`tests/test_title_selection.py` `53A2F027C0C5637534AC499BD1D717455ACF81EC4BC59AE18A142703E42D0882`。Markdown formatterはプロジェクトに未設定、READMEは自動整形していない。

## レビュー

資料 `build/review-title-selection/packet.txt` SHA256 `C70C4F23A2DD846F1D5D8FA3FC38203C8002A46F5660F11C53BDAB68274DFFD3`。秘密・認証値・利用者の非公開データを除外し、編集・状態変更・追加AIを禁止。各JSONに時刻・クライアント・モデル・結果を記録。共通ランチャーには資料と結果の絶対パスおよび `-PublicPacketConfirmed` を指定。

| 対象 | 実行・結果 |
| --- | --- |
| Luna gpt-6-luna low | 専用エージェントから指摘なし。資料の実読は応答から確認できず、SHAは主担当提示値で独立確認なし。`luna.txt`。 |
| Antigravity gemini-3.8-flash-low | `Invoke-FreeCliReview.ps1 -Reviewer Antigravity`、`Antigravity.json`。解放から未解放への移行は現コードに存在せず、通常難易度の小文字表記は仕様に明記されていることを照合。 |
| Jules サービス既定 | `jules remote list --repo` で接続確認、`jules new --repo tomiya7688/obake-no-tamayoke` でsession `1378024091842586228` が作成された。確認期限後に `jules remote pull --session 1378024091842586228` は `No diff found in the remote VM` を返し、レビュー本文は未確認。`jules.txt`。受付をレビュー完了とは扱わない。 |
| Continue poolside/laguna-s-2.1:free | `Invoke-FreeCliReview.ps1 -Reviewer Continue`、`Continue.json`: HTTP 404、本文なし。 |
| Qwen Code | 今回の `Get-ReviewClients.ps1` は旧経路停止・代替無料経路未設定と検出し未依頼。`qwen.txt`。 |
| Grok grok-4.7 low | `Invoke-FreeCliReview.ps1 -Reviewer Grok`、`Grok.json`: `policy_violation` 中断、本文なし。 |
| 追加 Ori nemotron free | `Invoke-ExtraFreeReview.ps1 -Reviewer Ori`、`Ori.json`: 期限内無応答。 |

PR作成・更新なし。Haiku/Copilotは最新方針により依頼しない。省略を成功として数えない。前回の自動承認審査の時間切れによりexe更新は未実施で、既存exeには今回の変更と保存改善が含まれない。
