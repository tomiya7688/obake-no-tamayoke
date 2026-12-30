# おばけの弾除け

Python + pygame-ce で作った弾幕回避ゲームのプロトタイプです。自機は弾を撃たず、ボスが飽きて帰るまで弾を避けます。ゲームルールは [仕様書](docs/README.md) を参照してください。

## Windowsで遊ぶ

リポジトリをダウンロードして展開し、`run.bat` をダブルクリックします。初回だけ Python 3.10 以降が必要です。`run.bat` が `.venv` を作成して必要なライブラリを自動でインストールし、ゲームを起動します。2回目以降はインストールを省略します。pygame-ceを使うため、Python 3.14でもwheelから導入できます。

Pythonを入れたくない人へ配る場合は、開発用PCで `build_windows.bat` を実行します。必要な環境も自動で準備されるため、ゲームを先に起動する必要はありません。ビルド前に公式原本とライセンスを照合し、欠落・不一致の場合は中止します。生成される `dist/ObakeNoTamayoke.exe` を配布してください。受け取った人はPythonやPygameをインストールせずに起動できます。Windows向けexeはWindows上でビルドしてください。

セットアップが途中で失敗した場合は、原因を解消して同じバッチを再実行してください。依存関係の更新やPygameの欠落を検出すると再インストールします。準備だけを行う場合は `run.bat --setup-only` を使えます。

ビルド用PyInstallerは `requirements-build.txt` に固定しています。依存導入・ビルド時の一時ファイルとpipキャッシュは、このフォルダーの `build/` に作成します。

タイトル画面で自機と難易度を選び、Enter キーで開始します。矢印キーまたは WASD で移動します。ゲーム中に果物を拾うと残機が1増え（最大6）、すり抜けカードを拾うと3秒間弾に当たらず、スコアカードを拾うと100点加算されます。

通常ステージは中ボスとラストボスの順に進みます。ボスは発射位置を示す仮の図形で表示され、飽きると発射を止めて画面上へ去ります。残った弾を避けながら退場を待つと、次のボスまたはクリア画面へ進みます。現時点の仮調整値は各ボス25秒、退場1.5秒です。

各ボスの開始1秒間は上から登場し、発射しません。この1秒は上記の持ち時間に含まれます。発射中心は画面内の図形と同じy=165へ変更したため、従来より自機までの到達時間が短くなっています。ExtraはLunaticを基準に弾数・速度を1.35倍、発射間隔を0.78倍とした仮調整です。弾数は整数に丸めます。バランスは引き続き調整します。

LunaticをクリアするとExtraステージが解放されます。解放情報はユーザーのホームフォルダーに保存され、次回起動後も利用できます。解放後、タイトル画面で上下キーを押すと通常難易度とExtraを選べます。Extraも中ボス・ラストボスの2段階で、各16.25秒と退場1.5秒の仮実装です。Extraの弾幕は通常難易度の選択履歴に左右されません。ボスの正式キャラクター・弾幕・演出・数値は調整中です。

解放情報を保存できなかった場合は、クリア画面とタイトル画面に表示されます。その間もExtraは遊べますが、終了すると解放状態は失われます。保存先の権限や空き容量を確認し、Sキーで再保存してください。

解放状態の保存先は `~/.obake-no-tamayoke/progress.json` です。保存時は同じフォルダーに一時ファイルを書いてから置き換えるため、置き換えに失敗した場合は既存ファイルを残します。再保存に成功すると警告は消えます。プロセスの強制終了や停電に対する永続化は未検証です。

## 操作

| 操作 | キー |
| --- | --- |
| 自機選択 | タイトル画面で左右矢印 |
| 難易度・Extra選択 | タイトル画面で上下矢印 |
| 移動 | 矢印キー / WASD |
| 低速移動 | 移動中に左右いずれかのShiftを押す |
| 一時停止 / 再開 | P |
| 一時停止からタイトルへ戻る | T |
| ゲームオーバーからリトライ | R |
| 決定 | Enter / Space |
| 終了 | Esc |

Escはどの画面からでも終了します。別ウィンドウへの切替や最小化でも自動で一時停止します。ウィンドウを復元してフォーカスを戻した後、Pキーで再開してください。フォーカスがない間や最小化中のPキーでは再開しません。一時停止中は弾・残り時間・無敵時間も止まります。

クリア画面とゲームオーバー画面では、そのプレイの被弾回数と果物・各カードの取得数を表示します。残機が最大でも果物を拾えば取得数に含めます。リトライや新しいプレイの開始時に集計はリセットされ、保存はされません。

Shiftを押している間の移動速度は通常の半分です。自機の赤い円は弾との当たり判定を表します。アイテムの取得範囲は赤い円より少し広くなっています。斜め移動でも速さは一定で、低速移動によって当たり判定は変化しません。

弾幕の数値、画面サイズ、残機アップアイテムの出現頻度など、仕様書で未決定の項目には仮の値を使用しています。タイトル・クリア・ゲームオーバーとプレイ中の情報欄では公式原本を額縁付きで表示します。操作する自機は、透過済み画像を準備するまで仮図形を表示します。

公式キャラクター素材の原本・ライセンスは [素材の記録](assets/characters/README.md)、未実装の導入方針は [素材導入設計](docs/character-assets-plan.md) に記録しています。原本の照合には `python tools/verify_character_assets.py` を実行します。

透過済みの表示用画像を用意した場合、`assets/characters/runtime/Maru.png` と `Kadoka.png` から読み込みます。未準備・不正な画像の場合は仮図形を表示し、タイトル画面に案内します。原本が欠落・不正な場合もタイトルに案内します。現在、表示用画像は未同梱です。

弾幕の現行値と実プレイによる調整手順案は [難易度調整案](docs/difficulty-calibration.md) に記録しています。

開発用の再現条件を揃えた試遊には `.venv\Scripts\python.exe tools\playtest.py --seed 123` を使えます。アイテム抽選の乱数シードを指定し、解放情報は通常とは別の `build/playtest/progress.json` に保存します。操作やフレーム時間は再現されません。リトライでは乱数列が続くため、同じシードの先頭から始めるには再起動してください。

逆算生成ステージ（基準の移動・停止軌道に当たらない弾だけを密に配置したステージ）を試すには `--safe-path` を付けます。

```powershell
.venv\Scripts\python.exe tools\playtest.py --seed 123 --safe-path
```

## 開発者用ステージエディタ・ステージ追加ツール（ゲーム本体と別）

各難易度（`easy` / `normal` / `hard` / `lunatic` / `extra`）に15ステージずつ（計75ファイル）を `stages/<difficulty>/stage_01.json` 〜 `stage_15.json` として管理しています。

- GUIエディタ（Tkinter、Pygame不要）: `.venv\Scripts\python.exe tools\stage_editor.py`
  - キャンバスをクリックして移動点を追加し、「停止を追加」で停止区間を入れ、「弾を逆算生成」で非接触を検証した弾幕をプレビューできます。「stages/ に新規追加」で次の番号のステージJSONを追加保存できます。
- 開発者CLI:
  - 全ステージ一覧: `.venv\Scripts\python.exe tools\generate_stages.py list`
  - 全ステージの非接触検証: `.venv\Scripts\python.exe tools\generate_stages.py verify`
  - ステージ1件追加: `.venv\Scripts\python.exe tools\generate_stages.py add --difficulty lunatic --title "Custom Rush"`
  - 全75ステージの再生成: `.venv\Scripts\python.exe tools\generate_stages.py generate-all --count 15`

## 開発時の整形

進行処理の変更後は `.venv\Scripts\python.exe -m ruff format main.py stage_progress.py tests/test_stage_progress.py`、確認は同じコマンドの`format`直後に`--check`を付けて実行します。関連テストは `.venv\Scripts\python.exe -m unittest discover -s tests -v` です。

リポジトリ直下で `run.bat --dev` を実行すると、Ruff 0.14.0とビルド用依存をEドライブ内のキャッシュ・一時領域を使って導入できます。`format.bat` で起動準備処理とそのテストを整形し、`format.bat --check` で書き換えずに確認します。ゲーム本体を変更する場合は、同じ設定で `.venv\Scripts\python.exe -m ruff format main.py` と `.venv\Scripts\python.exe -m ruff format --check main.py` を実行します。生成物・venv・レビュー資料は対象外です。

保存処理の変更時は `.venv\Scripts\python.exe -m ruff format main.py tests/test_progress_saving.py`、同じ対象に `format --check`、上記の unittest を実行します。保存テストは実ファイルと失敗を模擬した置き換えを使い、GUIの手動操作を代替するものではありません。

弾と自機の衝突は、1フレーム内の相対移動を調べます。自機が画面端に達する場合は到達時点で経路を分け、無敵時間がフレーム途中で切れる場合は切れた後だけを被弾対象にします。判定半径は従来と同じです。関連テストは `tests/test_swept_collision.py` にあります。

ボスの退場完了をフレーム途中にまたぐ場合は、退場までの弾の衝突を先に判定します。残機がなくなった場合はゲームオーバーとなり、クリアやExtra解放には進みません。中ボス退場後の残り時間は次のボスに引き継ぎます。関連テストは `tests/test_stage_progress.py` にあります。

アイテムも1フレーム内の移動経路で取得を判定します。同じ更新内では接触時刻の順に取得・被弾を処理し、完全に同時なら弾を優先します。弾やアイテムは、生成時刻以降の時間だけ移動・判定します。関連テストは `tests/test_swept_pickups.py`、`tests/test_collision_timing.py`、`tests/test_spawn_timing.py`、設計は [接触時刻の設計案](docs/collision-timing-design.md) を参照してください。
