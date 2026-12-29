# 表示用キャラクター画像の読み込み

`runtime/Maru.png` と `runtime/Kadoka.png` が用意された場合、それぞれ透過画像を読み込み、可視領域を最近傍補間で拡縮して描画する。欠落・破損・完全透明・完全不透明はそのキャラクターを仮図形へ戻し、タイトル画面に案内する。画像使用時は出典を表示する。原本の加工・表示用画像の生成は行っていない。

- Ruff 0.14.0で `main.py bootstrap.py character_sprites.py tests/test_character_sprites.py tests/test_bootstrap.py` に `format` と `format --check` を実行。通常ユーザー環境の全78テスト成功後、完全透明画像の追加検証を加え、最終状態の画像テスト5件が成功。合成画像で選択・拡縮・減光・フォールバック、PyInstallerの展開先を想定したパス、ビルド引数を検証。SDL dummyで一部の画像と保存警告を同時表示したタイトルを描画・目視した。実画面・実素材・通しプレイではない。
- 実際のPyInstaller 6.22.3の引数パーサで、Windows絶対パスを含む `SOURCE:DEST` のライセンス・runtime指定が解釈できることを確認。ビルド本体は実行しておらず、テスト中に表示された `Build complete` は `run` をモックしたテストの出力。成果物・同梱・別の作業ディレクトリからの起動は未検証。
- 最終SHA256: `character_sprites.py` `82C88D4181780B1253EA795C03CB5A8E0546A2721106F8C17E385E1EE4C73279`、`main.py` `C6BCFC09063DEBFA506477F5E6664DF7B916B6B651A786C3BEE994C7267A5820`、`bootstrap.py` `3E507B81221211A235CBF0F175AABF423BCD0B313F74B540D822227BAFE8DD1D`、`tests/test_character_sprites.py` `72709A693EE7A0FB8AE996A023364DEE2330F21A3F906D2A71C046913ABDD39A`、`tests/test_bootstrap.py` `FE4095257E5F3A36A73B6CD62A4F1E45E21BB193FAD908C9CF0EA26AAC9CB53D`。
- Luna gpt-6-luna low: 原本までビルド同梱される点を指摘。ライセンスと存在する場合の `runtime/` のみに絞り、再確認。ライセンス欠落時のエラー処理も後から追加し、再確認済み。
- Antigravity: 初回資料 `build/review-sprite-loading/packet.txt` SHA256 `C84600FD5E58A3764AC620C15D4A536A61C04F96F06C35C6033179901686C4D9`、追資料 `followup.txt` SHA256 `C72FD17F85374981134D807BA4EBD903767E8AA3612620902FDD3A6657A13BF6` に回答。ライセンス欠落を早期に明示する提案を採用し、テスト追加。Windowsの `SOURCE:DEST` は上記の実際のパーサで確認。`Obake_Lisense` は実際のリポジトリ名。描画位置の見え方は実画像を用意した後に検証が必要。完全透明画像は例外を捕捉して仮表示に戻すことを追加テストした。追資料はライセンス欠落処理の追加前。
- ContinueはHTTP 404、Grokは `policy_violation`、追加Oriは応答期限切れ。Qwenは今回の検出で旧経路無効・代替無料経路未設定。Julesは先行依頼の未完了を理由に直前の新規依頼が自動承認審査に拒否されており、今回は未依頼。Haiku/Copilotは停止方針に従い、PR作成・更新なし。未取得をレビュー成功とは扱わない。
- 公式画像の背景加工と表示用画像は未準備。先行作業の通常ユーザー権限ビルド申請は自動承認審査が2回期限切れとなり開始されていない。既存exeは今回の変更を含まない。
