# Extra解放の保存と再試行

- ローカルHEAD `4bfd67579d5c3f3a3dae180704ad7268585135ca`、fetch成功後のorigin/main `247661539fa873bbe7a27910cc5b0949e69e28d9`。ローカルは3コミット遅れ。worktreeはEドライブ上の既存checkoutのみ。既存の未追跡実装を維持し、stage・commit・pushなし。
- `main.py`: 同じディレクトリの一時ファイルにJSONを書き、閉じてから `os.replace`。失敗時は既存ファイルを残し、今回作った一時ファイルの削除を試みる。解放が未保存の場合はクリア・タイトル画面に警告を出し、Sで再試行。保存済みの解放は再書込しない。強制終了・停電に対する耐久性は未検証。
- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py tests/test_progress_saving.py`、同対象に `ruff format --check` 成功。通常ユーザー権限で `.venv/Scripts/python.exe -m unittest discover -s tests -v` は30件成功。実ファイルに対する置換失敗・成功・読込、合成イベントで再試行を確認。SDL dummyでタイトルとクリアの警告画像を描画・目視。実OSのキー操作と通しプレイは未実施。
- READMEに保存設計・検証方法、AGENTSに実在資料へのリンクを追加。Markdown用formatterはこのプロジェクトに未設定で、これらは自動整形していない。リンク先の存在は確認済み。
- 最終ソースSHA256: main.py `6F423D6E1C25D2FF8AD5F6CCE9247F461D1A73409986A07B81D482A867F90E50`、tests/test_progress_saving.py `4DF96E41F5D1DBB69EEBDC58ABC59C4657C0E24F24F93244E6F89141FD7F3045`。

## レビュー

資料 `build/review-save-20261106/packet.txt` SHA256 `17D53E31902238961F20B9567B0DEDEBFA1F257DB5EC2395D245441D9FE230DD`。秘密・認証値・利用者の非公開データを除外。以下の共通ランチャーは資料と結果の絶対パス、`-PublicPacketConfirmed` を指定し、全員に編集・状態変更・追加エージェントを禁止。各JSONに日時・モデル・理由を保存。

| レビュアー | 今回の結果 |
| --- | --- |
| Luna gpt-6-luna low | 専用エージェントは資料ファイルを開けず、主担当が提示した概要に指摘なし。全文・SHAの独立確認はできていない。`luna.txt`。 |
| Antigravity gemini-3.8-flash-low | `Invoke-FreeCliReview.ps1 -Reviewer Antigravity`、`Antigravity.json`: 応答期限切れ。 |
| Jules 既定無料モデル | `jules remote list --repo` で対象接続あり。`jules new --repo tomiya7688/obake-no-tamayoke` の権限申請は自動承認審査が2回期限切れ、依頼は未実行。`jules.txt`。 |
| Continue poolside/laguna-s-2.1:free | `Invoke-FreeCliReview.ps1 -Reviewer Continue`、`Continue.json`: HTTP 404、本文なし。 |
| Qwen Code | 今回の `Get-ReviewClients.ps1` の `clients.json` で旧経路無効・代替無料経路未設定。未依頼。 |
| Grok grok-4.7 low | `Invoke-FreeCliReview.ps1 -Reviewer Grok`、`Grok.json`: 応答期限切れ。 |
| 追加 Ori nemotron free | `Invoke-ExtraFreeReview.ps1 -Reviewer Ori`、`Ori.json`: 入力待ちタイムアウト、未完了。 |

PR作成・更新なし。Haiku/Copilotは最新方針により依頼しない。省略を成功と扱わない。共通レビュー手順を作業開始時と完了前に確認する。

## 配布物

`run.bat --build` は通常ユーザー権限の自動承認審査が2回期限切れとなり、ビルドは開始されなかった。`dist/ObakeNoTamayoke.exe` は前回版のままで、今回の保存改善を含まない。審査時間切れは危険判定を意味しない。
