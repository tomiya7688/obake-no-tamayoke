# PygameのUIA接続方式調査

## 設計結果

Pygameのウィンドウ識別子取得とWindows UIAプロバイダーは別の機能であることを一次資料で確認し、実装前にSDL所有ウィンドウへUIAプロバイダーを安全に接続できる最小Windowsプロトタイプを作る方針を追加した。`WM_GETOBJECT` の受け口、複合要素のFragment構造、画面遷移時の無効化、Pygameゲームループ上での直列化を実装条件にした。

設計正本: [accessibility-design.md](../accessibility-design.md)

## 根拠

- [pygame-ce display reference](https://pyga.me/docs/ref/display.html): `get_wm_info()` がウィンドウシステム情報を返すこと。
- [Microsoft UIA server-side provider](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-serversideprovider): `IRawElementProviderSimple` と複合要素のFragment要件。
- [Microsoft UIA provider exposure](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-howto-expose-serverside-uiautomation-provider): `WM_GETOBJECT` と `UiaReturnRawElementProvider`。

HWNDへの接続、UIAツリー、Windows実画面、スクリーンリーダー、配布exeは未検証。今回の作業は設計調査であり、UIA対応を実装済みとはしない。

## レビュー

- 公開資料 SHA256: `179CDA9C861A8D9C137BB9214B9EEB09D8C696468497AFBAED764A04B5ED69BE`。
- [今回の実行結果](2026-12-15-uia-provider-research-evidence.md)に同じSHAと各CLIの結果を記録。
- Luna: 制限時間内に応答なし。
- Continue: 制限時間内に応答なし。
- Qwen: 今回のクライアント検出で指定可能な非OpenRouter無料経路なし。未送信。
- Antigravity: 応答前にタイムアウト。
- Grok: 実行状態 `failed`、本文なし。
- Ori: 制限時間内に応答なし。
- Jules: 事前の `remote list --repo` では対象repoを確認。依頼処理時はTLS handshake timeoutとなり、レビュー本文を取得できず。

共有キュー実行ログ: `E:/projects/small_projects/shared-queue/logs/20261215-032525-review-obake-no-tamayoke.log`。レビュー本文未取得のため、設計文書へのレビュアー指摘は未確認。
