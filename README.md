<!-- MAGI -->
# diorama — 江戸の書斎

江戸の城の一室を模したジオラマを、そのまま個人サイトの入口にしたものです。部屋のモノをクリックすると、それぞれのページへ移動します。

**https://takeruhukushima.github.io/diorama/**

![江戸の書斎ジオラマ](public/edo-preview.webp)

- 3D は素の [Three.js](https://threejs.org/)（React / R3F なし）。正射影カメラで、カーソルに少し追従します（`prefers-reduced-motion` では止まります）
- 最初は画面に書斎全体を表示。右下のボタンで拡大・縮小し、左上の家紋で全景に戻ります
- ホバーでラベル、クリックで遷移。スマホは 1 回目のタップでラベルを表示し、同じモノかラベルをタップすると移動します
- 右上の目次からも各ページを開けます。子ページは書斎を背景に、スマホでは下から、PC では右から表示します
- WebGL が使えない・読み込めない・JavaScript が無効な環境では、テキストのリンク一覧を表示
- 中身は AT Protocol の PDS から、ブラウザが直接読み込みます。サーバーはありません
- [Void](https://void.cloud/)（Vite）で静的出力し、GitHub Pages に置いています

## モノと行き先

| モノ | ページ | データ |
|---|---|---|
| 甲冑・兜 | About | `id.career.profile`、Bluesky のプロフィール |
| 顕微鏡 | CV | `id.career.*`、`id.sifa.profile.position` |
| 地球儀 | 来歴 | 学歴・職歴の時系列 |
| 棚の書物 | 論文一覧 | `id.career.authorship` → `pub.paper.reference`、`id.career.presentation` |
| からくり | OSS 一覧 | `id.career.openSourceContribution` |
| 書類の束 | Blog | `site.standard.publication` / `site.standard.document`（leaflet.pub） |
| 青い蝶 | 3lue-ch 掲示板 | `app.bsky.feed.post`（`#3lue-ch`） |
| 小判と紋所 | DeSci と AT Protocol | leaflet.pub の記事 1 本（準備中） |
| DNA とコイルの装置 | 核酸医療と磁気ハイパーサーミア | leaflet.pub の記事 1 本（準備中） |
| 刀 | 特設記事 | leaflet.pub の記事 1 本（準備中） |
| 「武」の掛け軸 | 個人サイトのトップ | https://takeruhukushima.github.io/ |

PDS の場所は DID（`did:plc:nmhfq335cddnwt4ovrq4gzsm`）のドキュメントから毎回解決します。データが空・取得できないときは、その旨を表示します。

### 特設記事を載せる

leaflet.pub に記事を書いたら、`src/section.ts` の `articles` にその記事の AT URI を入れます。本文は `src/leaflet.ts` が描画し、ページの見出しは記事のタイトルになります。

```ts
const articles: Record<string, string> = {
  desci: 'at://did:plc:.../site.standard.document/<rkey>',
  research: '',
  katana: '',
};
```

## 3lue-ch 掲示板

2ch 風のテキスト掲示板です。独自の lexicon は使わず、Bluesky の投稿そのものをスレ・レスとして扱います。

- `#3lue-ch` が付いた、返信ではない投稿をスレとして扱います（Bluesky アプリから投稿したものも並びます）
- 一覧と本文は Bluesky の公開 API（`searchPosts`、`getPostThread`）から取得します。閲覧にログインは不要です
- 各スレ・各レスに、Bluesky の該当投稿へのリンクを付けています
- AT Protocol OAuth でログインすると、スレ立て・返信ができます。投稿は本人の PDS に保存されます
  - 求める権限は `repo:app.bsky.feed.post?action=create`（投稿の作成）だけです
  - スレ立て時は本文末尾に `#3lue-ch` を自動で付けます
  - 返信の本文に `>>3` があれば、3 番のレスへの返信になります
- OAuth の `client-metadata.json` はビルド時に生成します（`SITE_ORIGIN` と base から）

**制限**：未ログインの公開検索 API は最新 100 件までしか返さないため、それより古いスレは一覧に出ません（URL を知っていれば開けます）。

## 開発

Node 24（`.npmrc` で 24.24.0 を指定）と pnpm を使います。

```sh
pnpm install
pnpm dev      # 開発サーバー
pnpm check    # 型チェック
pnpm build    # dist/client に静的出力（base は /diorama/）
```

開発中に掲示板のログインを試すときは、`localhost` ではなく `http://127.0.0.1:<port>/3lue-ch/` で開いてください（loopback クライアントとして動きます）。

### 構成

```
index.html          トップ（ジオラマ）
section.html        子ページ共通のひな形（ビルド時に各ページへ複製）
site/pages.ts       モノ→ページの対応、子ページと client-metadata.json の生成
src/main.ts         トップの初期化とフォールバック
src/scene.ts        Three.js のシーン、ホバー・クリック判定
src/menu.ts         トップと子ページで共通の目次
src/study.css       書斎の全景、目次、子ページ共通のレイアウト
src/section.ts      子ページの表示（PDS から取得）
src/board.ts        3lue-ch 掲示板
src/leaflet.ts      leaflet.pub の記事本文の描画
src/atproto.ts      DID → PDS の解決、listRecords / getRecord
public/edo.glb      ジオラマのモデル
public/objects/     目次と子ページに表示する各モノの透過画像
blender/            モデルを生成する Blender スクリプト
```

## デプロイ

`main` に push すると、GitHub Actions（`.github/workflows/pages.yml`）が型チェック・ビルドして GitHub Pages に公開します。リポジトリの Pages 設定は「GitHub Actions」です。

## Blender

モデルは `blender/` のスクリプトから生成しています。手順は [blender/README.md](blender/README.md) を参照してください。編集用の `edo.blend`（約 31MB）、確認用レンダリング、参考画像は重いため Git に入れていません。

## License

[MIT](LICENSE) © 2026 Takeru Fukushima
<!-- /MAGI -->
