# ミエグレヒーローズ

ブラウザで遊べるベルトスクロールアクションゲーム。
STAGE 1「三重重工正門」／ STAGE 2「三重重工ダム」 ― BLACK DEATH襲来 守れ本社工場編 ―

## 遊ぶ

- **本編**：https://sattimaxy-hue.github.io/miegure-heroes/
- **ミエグレ外伝 正門突破**（ミニゲーム単体）：https://sattimaxy-hue.github.io/miegure-heroes/gaiden/
- **Light版**（絵を軽くした版。古いスマホ向け）：https://sattimaxy-hue.github.io/miegure-heroes/light/
- **ボステスト**（ボスとすぐ戦える・技を選んで出させられる確認用）：https://sattimaxy-hue.github.io/miegure-heroes/boss-test/

スマホでもパソコンでも、開くだけで遊べる（インストール不要）。
パソコンは キーボード（←→↑↓・Z／X など）、スマホは画面のボタンで操作。
くわしい遊び方は [はじめにお読みください.txt](はじめにお読みください.txt) を見てな。

## 中身

| 場所 | 中身 |
|---|---|
| `index.html` | 本編（画像・音・プログラムが全部この1つに入ってる） |
| `intro.mp4` | オープニングムービー（`index.html` と同じ場所に置く） |
| `gaiden/index.html` | ミニゲーム「ミエグレ外伝 正門突破」の単体版（自動生成） |
| `light/index.html` | Light版（絵を半分の細かさにした軽い版。オープニング動画も中に入ってる。自動生成） |
| `boss-test/index.html` | ボステスト（確認用。自動生成） |
| `handheld/` | 携帯ゲーム機（Linux中華機など）向けのキット |
| `voice/manifest.json` | 録音ボイスの一覧（初期は空。音声ファイルを `voice/` に置いたら `tools/gen_voice_manifest.py` で再生成する） |
| `tools/build.py` | 外伝・ボステスト・Light を本編と携帯機キットから作り直すスクリプト（手で直すのは `index.html` と `handheld/game.js` だけ。くわしくは VERSIONS.md の「派生版の作り方」）。`--artifact` でアーティファクト用（絵を分けた形）も作れる |
| `tools/build_src/light_intro.mp4` | Light版に埋め込むオープニング動画の元 |
| `tools/gen_voice_manifest.py` | `voice/` 内の mp3/wav を走査して `voice/manifest.json` を書き出すスクリプト |
| `はじめにお読みください.txt` | 遊び方の説明書 |

## 版

v0.108（2026-12-11）― コード整理（軽微）：VERSIONS.md を追加、説明書（はじめにお読みください.txt）を現行化。デッドコードは全数調査の結果、削除対象なし。挙動の変更なし
v0.107（2026-12-11）― ボイス全38本の表情を強化（抑揚を上限寄りに上げ、モーラ単位のピッチと音の長さに強弱を付け直した第3版に差し替え）
v0.106（2026-12-11）― 戦闘員Cを女性ボイス化（grc_* 5本を追加し全38本を収録。録音ボイスの仕組みは v0.105 で追加：`voice/` に音声ファイルを置くと、その場面だけ録音ボイスが鳴る。ファイルが無い場面・環境では今まで通り効果音のみ）

## ボイス

キャラクターボイスは VOICEVOX で生成しています。
VOICEVOX:春日部つむぎ（グレーチングちゃん）／ VOICEVOX:白上虎太郎（イノブー）／ VOICEVOX:青山龍星（戦闘員A・B）／ VOICEVOX:冥鳴ひまり（戦闘員C）／ VOICEVOX:波音リツ（ヒステリックウェイブ）／ VOICEVOX:玄野武宏（瓦礫の王）
