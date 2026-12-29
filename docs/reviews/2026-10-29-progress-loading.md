# 保存データの破損時の読み込み

- BASE/HEAD `4bfd67579d5c3f3a3dae180704ad7268585135ca`。fetch成功、origin/mainは `247661539fa873bbe7a27910cc5b0949e69e28d9` で3コミット先行（Issue運用・CI追加、仕様書変更なし）。worktreeはEドライブの既存checkoutのみ。既存の未追跡ファイルを維持し、stage/commit/pushなし。
- `main.py` の読込で不正UTF-8、過大なJSON整数、深い入れ子を含むデータの例外を捕捉し、未解放として起動を続ける。読み込み自体は保存ファイルを変更しない。後日Lunaticクリア時の保存は従来どおり上書きする。保存の原子性・失敗通知は今回の範囲外。
- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py tests/test_progress_loading.py` と同対象の `ruff format --check` 成功。通常ユーザー権限で `python -m unittest discover -s tests -v` 25件成功。サンドボックス内では既存bootstrapテスト4件が一時ディレクトリへのアクセス拒否で失敗した。
- 実ファイルで不正UTF-8、深い入れ子、巨大整数を読み込み、内容不変を確認。正常値と例外の一部はモックで検証。実GUI・通しプレイ・CI・今回のexe再ビルドは未実施。

## レビュー証跡

資料と結果は `build/review-progress/`（Git除外）。初回資料SHA256 `739A8A671AB5ADB279C1A5D5676538E0E161C94D99CBB2939A8702C13B3BFBDA`、修正再確認資料 `B87A846542FA7B7825FD46A6574D48C520AD76DB13386015FED92A69047815A7`。秘密・認証値を含めず編集と他レビュアー起動を禁止。日時は各JSONのtime（2026-10-29 JST）。

| 対象 | 実行・結果 |
| --- | --- |
| Luna gpt-6-luna low | 専用サブエージェントに資料内容を提示。指摘なし。資料ファイルを直接読めず、SHAは主担当提示値。初回修正前のレビュー。 |
| Haiku low | `Invoke-LocalReview.ps1 -Reviewer Haiku -InputFile packet.txt -OutputFile Haiku.json -PublicPacketConfirmed`。返答あり。巨大整数・深いJSONと実ファイル検証の指摘を修正。`followup.txt` / `Haiku-followup.json`で再確認、重大・高の指摘なし。保存の原子性等は別課題。 |
| Antigravity gemini-3.8-flash-low | `Invoke-FreeCliReview.ps1 -Reviewer Antigravity`、`Antigravity.json`。stream failed、本文なし。 |
| Jules 既定モデル | `jules remote list --repo` が `jules_tmp/jules.exe ENOENT` で失敗、接続・HEAD確認できず未依頼。 |
| Continue poolside/laguna-s-2.1:free | `Invoke-FreeCliReview.ps1 -Reviewer Continue`、`Continue.json`。応答なし期限切れ。 |
| Qwen nvidia/nemotron-3.5-lightning:free | `Invoke-FreeCliReview.ps1 -Reviewer Qwen`、`Qwen.json`。応答なし期限切れ。 |
| Grok grok-4.7 low | `Invoke-FreeCliReview.ps1 -Reviewer Grok`、`Grok.json`。実ファイルテストの指摘を修正。保存は起動時に行われず、Lunaticクリア時のみ行うことをコードで確認。`Grok-followup.json`で修正を確認。従来からの広いAttributeError捕捉とモックの改善は今後の候補。 |
| DeepSeek Harness Flash low | `Invoke-ExtraFreeReview.ps1 -Reviewer DeepSeekHarness` の通常ユーザー権限起動が自動承認審査で外部送信リスクを理由に拒否。未実施、迂回なし。 |

上記共通ランチャーには各資料の絶対パス、各結果の絶対パス、`-PublicPacketConfirmed` を指定。PR作成・更新なし。省略は成功ではない。レビュー・整形・追加無料の操作手順を開始時に読み、完了前にAGENTSとレビュー手順を再読。

最終ソースSHA256: `main.py` 7437DD21CEB9508A97830884AA200ED5121BBF584D179B76C631E0F864D39560、`tests/test_progress_loading.py` 263A5F719AF39E959778295F7D9CF99B4F69B51D850CC73C31984CC9CDC2500A。Jules・Luna・追加レビュー拒否の証拠はそれぞれ `jules.txt`、`luna.txt`、`deepseek-rejected.txt`。
