<!-- MAGI -->
# 江戸の城の書斎

`edo.blend` は Blender 4.3.2 で作成した編集用シーンです。テクスチャはファイルに内蔵しています。開いて `F12` で `edo.png` と同じ正射影カメラからレンダリングできます。

小物ごとに名前付きの親オブジェクト（Empty）を置いています。例えば `samurai_armor` の下に `kabuto`、`bookshelf` の下に `shelf_books` と `kimono` があります。`cutaway_ceiling` は採光を調整するための天井です。

## スクリプトから再生成する場合

`diorama/` で実行します。`textures.py` は `blender/diorama.jpeg`（参考画像。Git には入れていません）から「武」の墨跡を抽出します。ほかのテクスチャと形状はコードで生成します。

```sh
work=$(mktemp -d)
uv run --no-project --with pillow==12.3.0 --with numpy==2.5.2 python blender/textures.py "$work/maps"
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P blender/build.py -- "$work" 1800 16
```

上の例は `$work/edo-1800.png` に試し描きします。末尾の `1800 16` は横幅と最大サンプル数です。`2496 64 save` に置き換えると **`blender/edo.blend` と `blender/edo.png` を上書き** するので、手作業で編集したシーンは別名で保存してください。
<!-- /MAGI -->
