# 公式素材の透過情報と導入設計

- 今回は `docs/character-assets-plan.md` を更新。取得した `.ink` はそれぞれ `git hash-object` が公式のGit blob `5e5bbe1d530a34b197a27e790397ae5b704e4b6b` / `193827b1f4533ddbdb0224e70dcad6b2ed341a55` と一致。ローカルヘッダーのdeflateデータを解凍して、各192×192レイヤーPNGの全alpha値が255と確認した。Pythonの標準ZIP読込はCRCエラーだった。公式GIFは両方1フレームで透明色フラグなし。PNGも両方左上は不透明黒。
- 組み込み用の背景除去を内蔵画像生成ツールで1枚ずつ試行し、輪郭・顔が原本と一致しないため採用しなかった。入力は `build/maru-original.png` と `build/kadoka-original.png`。プロンプトは各キャラについて「外側の黒背景だけを透明にし、顔・輪郭・グレースケール・ポーズ・ピクセルを維持、描き直しや追加なし」。結果は各 `C:/Users/tomiy/.codex/generated_images/01a1874a-9399-7ec2-addc-dba2af01a606/exec-a80cf6e6-0b44-4c2b-9b04-ae492282084e.png` / `exec-d24fb3e5-d8ba-4d63-aeb6-742e211e7a0b.png`。生成物は製品に含めない。
- Antigravityの指摘を受け、確認済み素材の再調査を前提にしないこと、原本と実行用画像の配置、素材欠落時の警告と仮図形へのフォールバックを設計に追記。加工結果の忠実性が確認できるまで置き換えは保留。製品コード・画像・exeは変更なし。実際の背景除去、ゲーム内表示、実機プレイ、CIは未実施。Markdown formatterは未設定で自動整形未実施。
- fetchは通常ユーザー権限で成功。開始時のローカルHEAD `4bfd67579d5c3f3a3dae180704ad7268585135ca`、worktreeはEドライブの既存checkoutのみ。未追跡ファイルを保持し、stage・commit・pushなし。

## レビュー

初回資料 `build/review-asset-inspection/packet.txt` SHA256 `3181728F839786A0C38DDB0CD5A3B56688B161847B76C53701E1673F15E2ED69`。秘密・認証値・利用者の非公開データを除外。各共通ランチャーに対象資料と結果の絶対パスと `-PublicPacketConfirmed` を指定し、編集・状態変更・追加AIを禁止。JSONに日時・クライアント・モデル・結果を記録。

| 対象 | 今回の結果 |
| --- | --- |
| Luna gpt-6-luna low | 専用エージェントが資料を読めず未確認。 |
| Antigravity gemini-3.8-flash-low | `Invoke-FreeCliReview.ps1 -Reviewer Antigravity`、`Antigravity.json`。上記の設計上の曖昧さを修正。実在する `Obake_Lisense` はリポジトリ名なので変更しない。 |
| Jules サービス既定 | `jules remote list --repo` で対象接続確認。`jules new --repo tomiya7688/obake-no-tamayoke` はHTTP 400 `FAILED_PRECONDITION`、セッション未作成。 |
| Continue poolside/laguna-s-2.1:free | `Invoke-FreeCliReview.ps1 -Reviewer Continue`、`Continue.json`: HTTP 404、本文なし。 |
| Qwen Code | `Get-ReviewClients.ps1` の今回の検出では旧経路停止、代替無料経路未設定。未依頼。 |
| Grok grok-4.7 low | `Invoke-FreeCliReview.ps1 -Reviewer Grok`、`Grok.json`: `policy_violation` 中断、本文なし。 |
| 追加 Ori nemotron free | `Invoke-ExtraFreeReview.ps1 -Reviewer Ori`、`Ori.json`: 別の追加レビューが稼働中のため実行せず。 |

指摘修正の再確認資料 `followup.txt` SHA256 `7162B61058EF5E68B14C6940B0952EC429EE1027852275385C2B9CB2BF2CD48C`。`Antigravity-followup.json` はstream failedで本文なし。未実施・失敗をレビュー成功と扱わない。PR作成・更新なし。Haiku/Copilotは最新方針に従い依頼しない。
