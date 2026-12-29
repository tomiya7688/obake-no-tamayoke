# クリア画面の原本表示

クリア画面にも選択中のキャラクターの原本ポートレートを使用し、原本を読めない場合は既存の仮表示に戻す。レビューで判明した「原本だけ欠落してもタイトルに警告されない」ケースを修正し、原本とプレイ用画像の状態を別々に表示する。原本画像は加工していない。

- Ruff 0.14.0: `.venv/Scripts/python.exe -m ruff format main.py character_sprites.py tests/test_character_sprites.py` と同対象の `format --check` が成功。通常ユーザー環境で全83テスト成功。ログ中の `Build complete` はビルドをモックしたテストの出力で、実ビルドではない。原本とライセンスの固定ハッシュ照合も成功。
- SDL dummyで両キャラクターのクリア画面を描画・目視し、Lunatic解放、Extraクリア、保存失敗警告も確認。原本・プレイ用画像の両方がないタイトルも描画・目視した。実ウィンドウの操作や通しプレイではない。
- 最終SHA256: `main.py` `D8EC4072011C110C1F9FC0BB2DEAFB611CA205DB43E01A1C3FD5E40F26F705F2`、`character_sprites.py` `2511D8506DACE4FB84D752EA82FDB87C261E1CB0656BF0D9EAFAAAB47563235F`、`tests/test_character_sprites.py` `EB7B5B5B504F81B220B172B66DF87B5D0C3DB8EBE8E4D84E0E11FCD1B08630CF`。
- Luna gpt-6-luna low: クリア画面の選択・フォールバック・既存警告を確認。原本の欠落表示を追加後にも再確認し、具体的問題なし。
- Antigravity: 初回資料 `build/review-clear-portrait/packet.txt` SHA256 `AEE10EB71B639E3D90B35B816F1DC216A2E0676E2814F9DEE857CCC7FD711D8C` で原本欠落の警告を指摘し、タイトル表示とテストを追加。追資料 `followup.txt` SHA256 `46E1FB033B5676C2136C852A5D0B41B63F908E54A982B283D5317A28E50FA12B` で、別ファイルの `draw` を同一クラスの重複と誤認し、テスト画像が不透明と懸念した。実際は別クラスで、フィクスチャは透明な余白を作り、該当テストも成功。原本2点は固定SHAの192×192の正方形。
- ContinueはHTTP 404、Grokは `policy_violation`。追加Oriは別の追加レビューが実行中と報告され、依頼を省略。Qwenは今回の検出で旧経路無効・代替無料経路未設定。Julesは先行依頼の未完了を理由に直前の新規依頼が自動承認審査に拒否されており、今回は未依頼。Haiku/Copilotは停止方針に従い、PR作成・更新なし。未取得をレビュー成功と扱わない。
- プレイ中の透過画像は未準備。実ウィンドウでの通しプレイと、変更を含むWindows exeのビルド・配布確認は未実施。
