# 公式原本のポートレート表示

タイトルとゲームオーバーに、選択したキャラクターの原本を黒背景ごと額縁付きで表示する。画像ファイルは加工せず、表示時に最近傍補間で拡縮する。原本のSHA-256が不一致・欠落・読込不能なら従来の仮図形へ戻す。プレイ中は別の透過画像が必要で、未準備時は仮図形のまま。タイトルにはその状態と素材出典を表示する。

- ビルド前に原本・ライセンスの固定ハッシュを照合し、不一致・欠落時はPyInstaller起動前に中止する。同梱指定はライセンスと原本、および存在する場合の表示用画像。実際のexeビルドは行っていない。
- Ruff 0.14.0で `main.py bootstrap.py character_sprites.py tests/test_character_sprites.py tests/test_bootstrap.py` に `format` と `format --check` を実行。通常ユーザー環境で全81テスト成功。原本とライセンスの照合も成功。テスト中の `Build complete` はビルドコマンドをモックした出力であり、実ビルド成功ではない。
- SDL dummyで両キャラクターのタイトル・ゲームオーバーを `build/original-title-{0,1}.png`、`build/original-gameover-{0,1}.png` に描画して目視。実ウィンドウでの操作・通しプレイとは異なる。実機表示と配布exeの同梱・別作業ディレクトリ起動は未検証。
- 最終SHA256: `main.py` `3BB9CAF7DB202BA73235BEF6DBED9DA9139D90AEDB3CA94210E207AD1FDB2B71`、`bootstrap.py` `C73F697997DCEE3FED3322442D1A00B1E08083FA053635A1E850E4FA3A123993`、`character_sprites.py` `0D2AA7BA83FA257DA5D3F8C9388FE0C915AC0409FD9587EB2FE05DDC3B8DACD5`。レビュー資料 `build/review-original-portraits/packet.txt` SHA256 `482336B091CDF844EA9D2AE3EFD68FD6D53E1F29FCF4B2A383D5541EC26DD446`。
- Luna gpt-6-luna low: ビルド時のライセンス内容未検証を指摘。既存の原本・ライセンス照合をビルド前に追加し、成功・失敗のテストと再レビューを実施。
- Antigravity: `--add-data` のWindowsコロン区切り、メソッド重複、画像縦横比、URL表記を指摘。固定版PyInstaller 6.22.3の実際のWindows引数パーサはコロン区切りを解釈することを前作業で確認。2つの `draw` は異なるファイルの別クラス。固定SHAで確認する両原本は192×192。ローカル公式リポジトリのoriginは `Obake_Lisense`。実ビルド未検証の境界は維持する。
- ContinueはHTTP 404、Grokは `policy_violation`、追加Oriは応答期限切れ。Qwenは今回の検出で旧経路無効・代替無料経路未設定。Julesは先行依頼の未完了を理由に直前の新規依頼が自動承認審査に拒否されており、今回は未依頼。Haiku/Copilotは停止方針に従い、PR作成・更新なし。未取得をレビュー成功とは扱わない。
- 公式画像の背景加工・プレイ中の透過画像は未準備。先行作業の通常ユーザー権限ビルド申請は自動承認審査が2回期限切れとなり開始されていない。既存exeは今回の変更を含まない。
