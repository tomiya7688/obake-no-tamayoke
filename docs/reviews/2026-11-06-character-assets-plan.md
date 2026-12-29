# 公式素材導入の設計調査

- ローカルHEAD `4bfd67579d5c3f3a3dae180704ad7268585135ca`、通常ユーザー権限のfetch成功後のorigin/main `247661539fa873bbe7a27910cc5b0949e69e28d9`。worktreeはEドライブの既存checkoutのみ。実装は未追跡のまま保持し、stage・commit・pushなし。
- [設計書](../character-assets-plan.md)を追加し、READMEとAGENTSから参照。公式リポジトリの固定コミット・PNGと編集用データのGit blob、ライセンス本文、キャラクター設定を確認した。192×192原本PNGの全alpha値は255、1920×1920表示PNGの左上alphaも255。Aseprite原本は各1フレーム・1レイヤーで解凍したセルのalphaは全て255。画像を表示して目視し、製品へは追加していない。
- 設計は出典、背景除去のリスク、描画位置と当たり判定の分離、onefile同梱、検証境界を記録する。製品コード・exeは変更していない。実際の背景除去、ゲーム内描画、GUI・通しプレイ・CIは未実施。Markdown用formatterは未設定で、自動整形は未実施。リンクと取得した画像のヘッダー・ピクセル・編集用セルを確認した。

## レビュー

初回資料 `build/review-assets-design/packet.txt` SHA256 `ACCC1A9E542EB0AD86466C7E43FA4BF53383B8676140A1BA0D05D6F7126FAD68`。秘密・認証値・利用者の非公開データを除外し、編集・状態変更・追加レビューを禁止した。実行日時・クライアント・モデル・結果は各JSONを参照。以下のランチャーは資料と結果の絶対パスおよび `-PublicPacketConfirmed` を指定。

| 対象 | 実行・結果 |
| --- | --- |
| Luna gpt-6-luna low | 専用エージェントが資料を読めず未実施。概要だけでは根拠不足と返答。 |
| Antigravity gemini-3.8-flash-low | `Invoke-FreeCliReview.ps1 -Reviewer Antigravity`、`Antigravity.json`。背景除去の連結漏れ、描画基準、検証の分離を指摘し、設計に反映。修正範囲の `followup.txt` SHA256 `8B2EC71429564676F1376F0AA7A4F638A7B62B6E8014AF21406E4DF43B0BAB5E` を再確認依頼したが `Antigravity-followup.json` はstream failedで未完了。 |
| Jules サービス既定 | 対象リポジトリの接続を確認。`jules new --repo tomiya7688/obake-no-tamayoke` はHTTP 400 `FAILED_PRECONDITION` でセッション作成失敗、レビュー未実施。 |
| Continue poolside/laguna-s-2.1:free | `Invoke-FreeCliReview.ps1 -Reviewer Continue`、`Continue.json` はHTTP 404、本文なし。 |
| Qwen Code | `Get-ReviewClients.ps1` は旧OpenRouter経路停止・代替無料経路未設定と返答し、未依頼。 |
| Grok grok-4.7 low | `Invoke-FreeCliReview.ps1 -Reviewer Grok`、`Grok.json` は `policy_violation` で中断。本文なし。 |
| 追加 Ori nemotron free | `Invoke-ExtraFreeReview.ps1 -Reviewer Ori`、`Ori.json` は期限内無応答。 |

初回レビュー後に追加した編集用セルの解析結果は、主担当が実データを解析したもので、外部レビューでは未確認。省略を成功と扱わない。Haiku/Copilotは最新方針により依頼せず、PR作成・更新なし。
