# 公式素材の原本と照合

- ローカル `E:/projects/Obake_Lisense` のHEAD `c433ef497d7007f169d07a4eb4f918a73aa994b4` を確認。原本2枚と日本語ライセンスを加工せずコピーし、両画像のGit blob `de2daa4a6478d2ec76d0fa44f73d2bd05bda479b` / `c2bb17d129fe2fb71045d870a5e0bc87b17abe4c`、ライセンスblob `72fa48846417bb943f0572eb835bb3a7f1880d7a` を照合。Gitのテキスト改行変換があるため、ライセンスの検証時はCRLFをLFに正規化する。画像はバイト単位で照合する。
- `.venv/Scripts/python.exe tools/verify_character_assets.py` は3点すべて成功。Ruff 0.14.0で `tools/verify_character_assets.py tests/test_character_asset_verification.py` を `format` / `format --check` し成功。改行処理の追加前に全70テスト成功、追加後に素材照合の2テストが成功。欠落・内容変更・LF/CRLFを検証。
- 最終SHA256: 検証器 `9AB4F320D58611E3E9258C43D6E986943DA52A010E4FE591A073BEEED88745D3`、テスト `F3D993EC4F8F50D4FE9119CA6DC2CDAEE3E26333588788E0001BA5798CB7DF60`。レビュー資料 `build/review-original-assets/packet.txt` SHA256 `DC84ADF2D2BDFEFFD9B509A3D9EB4FAC070D895BE681D7517564028D34F96886`。画像本体はレビュー資料に含めない。
- Luna gpt-6-luna low: 原本の一致とライセンスのGit改行変換を確認。正規化対応後も再確認し、具体的指摘なし。Antigravity: 孤立CRの扱い、ルート外でのテスト直接実行、パス表示を指摘。対応範囲は記録どおりLF/CRLF、標準テストはルートでのunittest discoverであり、表示のスラッシュも処理上問題なしと判断。
- 追加Ori: 無料経路から回答、提示範囲に具体的不具合なし。ContinueはHTTP 404、Grokは `policy_violation` で本文なし。Qwenは今回の検出で旧経路無効・代替無料経路未設定。Julesは先行依頼の未完了を理由に直前の新規依頼が自動承認審査に拒否されており、今回は未依頼。各結果は資料と同じフォルダー。Haiku/Copilotは停止方針に従う。PR作成・更新なし。
- 背景処理、ゲーム内描画、PyInstaller同梱、実画面での検証は未実施。画像・ライセンスを追加しただけで配布用exeが更新されたわけではない。
