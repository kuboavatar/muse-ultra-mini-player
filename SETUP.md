# SETUP

Ultra mini Player を Muse のワークスペースへ導入し、動作確認する手順です。  
外部エンジンや音声モデルのダウンロードは不要です。

## 1. フォルダを配置する

このリポジトリ（`muse-ultra-mini-player`）を Muse のワークスペース内に置きます。

## 2. 必要なコマンドを確認する

ワークスペースのシェルで、Python 3・`ffmpeg`・Muse 標準の `tts` が使えることを確かめます。

```sh
python3 --version
ffmpeg -version | head -n 1
ls -l /opt/hatch/bin/tts
```

## 3. テストカードを1枚作る

このフォルダ（`muse-ultra-mini-player`）へ移動して実行します。

```sh
mkdir -p history/test
printf 'はーい、聞こえる？' > history/test/reply.txt
python3 make_ultra.py \
  --text-file history/test/reply.txt \
  --out history/test/card.html \
  --history-id <その都度変えるID>
```

正常に終わると、`history/test/card.html` とサイズ・チャンク数が表示されます。履歴IDは試すたびに変えてください（同じIDだと再生済み判定で自動再生しません）。  
生成済み音声は `cache/` に保存され、最初の一文で今の声を確かめたうえで、同じ会話・同じ声・同じ文のときだけ次回から再利用されます。

## 4. チャットで動作確認する

1. 生成された `history/test/card.html` の中身を、コードブロックにせず Muse の HTML カード（ウィジェット）としてチャットへ出力します。
2. 以下を確認できれば導入完了です。
   - プレイヤーが表示され、自動で喋り出すこと
   - 波形を押した位置から再生できること
   - チャットを開き直したときに再再生されないこと

## 5. 運用手順を AI に読ませる

毎回の返事での使い方は [SKILL.md](SKILL.md) にまとめてあります。Muse の AI が参照できるように読み込ませてください。
