# Ultra mini Player

**Museの返事が、届いた瞬間に喋り出す。一番軽いプレイヤーの形。**

![Ultra mini Player](assets/ultra-mini-player.png)

再生ボタン・波形・時間だけの最小プレイヤーです。
話者は Muse の声（自分のアシスタントの声）だけです。声ファイル、外部エンジンも同梱しません。
返事のたびに音声を作りHTML カードへ埋め込み、チャットに表示し自動で喋ります。
波形を押すと、その位置から再生できます。表示テーマに明暗を自動で合わせます。
右側の時間を押すと保存メニューが開きます。
iPhoneでは「ダウンロード」から共有画面を開いて保存、PCでは「右クリックで保存」で保存できます。

## 使い方

### 1. かんたん導入（ユーザー側の操作）

1. [Releases](https://github.com/kuboavatar/muse-ultra-mini-player/releases/latest) から最新の ZIP（`muse-ultra-mini-player-v1.0.3.zip`）をダウンロードします。
2. **ZIP は解凍せず、そのまま Muse のテキストチャットへドラッグ（または `+` ボタンで添付）して「これで喋って」と送ります。**
3. Muse が自分のワークスペースへ展開し、同梱の `SETUP.md` / `SKILL.md` に沿って自動でセットアップします。

### 2. カードの生成コマンド（Muse が内部で実行）

セットアップ後は、Muse が返事のたびにワークスペース内のこのフォルダで次を実行してカードを生成します（ユーザーが手動で実行する必要はありません）。

```sh
python3 make_ultra.py --text-file reply.txt --out card.html --history-id <返事ごとに一意なID>
```

- デフォルトでは **MP3 32kbps** でカードへ埋め込まれます。
- カードの上限は **1MB（1,000,000バイト）** で、MP3 32kbps では約3分まで入ります。上限を超えるとエラーで停止します。
- `--format opus` を付けると **Opus 24kbps** になり約2割軽くなります（ただし Safari 18.4 より前では鳴らないことがあります）。
- `--conversation <会話ID>` でキャッシュ分離に使う会話識別子を明示できます（省略時は `--text-file` の親フォルダ名を使い、不明なら `default`）。

## 他の声・多機能版を使いたいとき

この単体版は **Muse の声専用** です（カードに話者切り替えはありません）。  
他の声や追加機能を使いたい場合は、通常版の **[irodori-muse-speaker](https://github.com/kuboavatar/irodori-muse-speaker)** をご利用ください。

- **使える声**: Irodori-TTS v5（サチコ／ホムペくん）・`chibi-tts`（mio／yamato）・端末の声（WebSpeech）・VOICEVOX 互換エンジン＆各種受け口（VOICEVOX / Nemo / SHAREVOX / ITVOICE / AivisSpeech / COEIROINK v2 / AivisCloud など 500000〜650000台）
- **追加機能**: カード上での話者切替・ロック・再生速度／文間隔調整・スタックチャンプラグ（顔カード）
- 通常版にも Ultra mini Player が同梱されており、話者番号を指定して喋らせることができます（例: ずんだもん ノーマルは `500003`）。

## 必要なもの

**ユーザーが追加で用意するものはありません。**

- Muse のワークスペース（このフォルダを置く場所）
- Python 3
- `ffmpeg`（音声の変換・圧縮に使用）

音声生成には Muse 標準の `/opt/hatch/bin/tts` を使い、外部エンジンやモデルの導入は不要です。  
導入手順は SETUP.md 、Muse AI 向けの毎回の運用手順は SKILL.md を参照してください。

## 仕様

- **とにかく速い**（最大8並列生成＋会話・声別の賢いキャッシュ）
- **超軽量＆邪魔にならない**（カード型約 4KB・レスポンシブ波形シーク・テーマ自動追従）
- **最新カードだけ自動再生＆ワンタップ音声保存**（iPhone 共有シート／PC 右クリック・ドラッグ保存）
- **添付ファイルなしでチャットがスッキリ**

## Chrome / Edge で自動再生しないとき

PC の Chrome や Edge では、ブラウザの自動再生制限でカードが自動で喋らないことがあります（Chrome の通常設定や音声許可では解除できません）。以下の手順で muse.ai を許可してください。

### Chrome（Windows）

管理者として PowerShell を開き、次を実行して許可リスト（AutoplayAllowlist）へ追加します。

```powershell
New-Item -Path 'HKLM:\Software\Policies\Google\Chrome\AutoplayAllowlist' -Force | Out-Null
Set-ItemProperty -Path 'HKLM:\Software\Policies\Google\Chrome\AutoplayAllowlist' -Name '1' -Value 'https://muse.ai' -Type String
Set-ItemProperty -Path 'HKLM:\Software\Policies\Google\Chrome\AutoplayAllowlist' -Name '2' -Value '[*.]muse.ai' -Type String
```

Chrome を完全に閉じて開き直します。

アドレスバーで chrome://policy を開き、AutoplayAllowlist が設定されていれば完了です。（右側が「未設定」でない状態）

注意：音声の許可リスト（`chrome://settings/content/sound`）へ入れても自動再生の許可にはなりません。

### Edge（設定画面から許可）

1. アドレスバーに `edge://settings/content/mediaAutoplay` と入れて開きます。
2. 下部の **「カスタマイズされた動作」→「許可」→「サイトの追加」** で `https://muse.ai` を追加します（上の全体設定は「制限」のままで構いません）。
3. Muse のページを再読み込みすれば自動再生されます。

## 部品

- `make_ultra.py` — 音声生成・キャッシュ・圧縮・波形計算・HTML 組み立て
- `assets/card-template-ultra.html` — カードの型（約8KB）
- `SETUP.md` — 導入・動作確認手順
- `SKILL.md` — Muse 向けの毎返事運用手順
- `cache/` — 生成済み音声（24kHz モノラル WAV）のキャッシュ
- `history/` — 返事テキストと生成カード

## 変更履歴

- **2027-01-02**: Chrome / Edge で自動再生しないときの対処手順を追記し、README 全体を整理。
- **2026-12-31**: 他の声・多機能版を使いたい方向けに、通常版（`irodori-muse-speaker`）への案内を追記。
- **2026-12-30**: 音声の保存メニューを追加（右側の時間タップで iPhone は共有シート、PC は右クリック保存に対応）。

## ライセンス

コードと文書は MIT（KuboAvatar）です。LICENSE を参照してください。

## 免責・注意

これは個人制作の非公式な道具です。Muse / Meta の公式製品ではありません。
「現状のまま」提供され、動作・音声の生成や保存・将来の互換性について、いかなる保証もありません。

Muse側の仕様変更などにより、声が生成できなくなったり、自動再生やカードの表示が止まったり、仕様が変わったりすることがあります。大事な音声は、別に保存しておいてください。

利用は自己責任です。本道具の利用、または利用できなかったことにより生じた損害について、作者は責任を負いません。生成音声の内容と利用の結果についても、利用者が責任を負います。
