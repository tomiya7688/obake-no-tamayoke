# 公式キャラクター素材の原本

`original/` は [Obake_Lisense](https://github.com/tomiya7688/Obake_Lisense) のコミット `c433ef497d7007f169d07a4eb4f918a73aa994b4` から、加工せず複製した原本です。`LICENSE.md` は同じ版の日本語ライセンス正本です。

| ファイル | 元のGit blob |
| --- | --- |
| `original/Maru_original.png` | `de2daa4a6478d2ec76d0fa44f73d2bd05bda479b` |
| `original/Kadoka_original.png` | `c2bb17d129fe2fb71045d870a5e0bc87b17abe4c` |
| `LICENSE.md` | `72fa48846417bb943f0572eb835bb3a7f1880d7a` |

リポジトリ直下で `python tools/verify_character_assets.py` を実行すると、原本2点はバイト単位、ライセンスはCRLFをLFに正規化してからSHA-256を照合します。Gitの改行変換による差を許容し、本文の変更は検出します。出典の版は固定しており、最新版を自動取得するものではありません。

原本画像は不透明な黒い背景を含みます。タイトル・クリア・ゲームオーバーとプレイ中の情報欄では、背景を含めた原本を額縁付きで表示します。原本ファイルは加工せず、表示時のみ最近傍補間で拡縮します。操作する自機の透過済み画像 `runtime/Maru.png` と `runtime/Kadoka.png` は未準備で、仮図形に戻ります。ライセンスと、存在する原本・表示用画像をPyInstallerへ含める設定はありますが、配布用exeの同梱検証は未実施です。詳細は [素材導入設計](../../docs/character-assets-plan.md) を参照してください。
