#!/usr/bin/env python3
"""voice/ フォルダ内の音声ファイル(mp3/wav)を走査して voice/manifest.json を生成する。

使い方:
    python3 tools/gen_voice_manifest.py

- 対象フォルダは、このスクリプトの1つ上(=リポジトリ直下)の voice/。
- manifest.json にはファイル名だけの配列を書く(ゲーム側ローダーが読む形式)。
- 音声ファイルを voice/ に追加・削除したら、このスクリプトを再実行すること。
- 命名規約は ~/workspace/miegure-voice/VOICE_FILES.md を参照
  (gx_*/ib_*/grunt_*/hw_*/kb_*、末尾 _a/_b/_c は変種)。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_DIR = os.path.join(ROOT, "voice")
MANIFEST = os.path.join(VOICE_DIR, "manifest.json")
EXTS = (".mp3", ".wav")


def main():
    os.makedirs(VOICE_DIR, exist_ok=True)
    files = sorted(
        f for f in os.listdir(VOICE_DIR)
        if f.lower().endswith(EXTS) and os.path.isfile(os.path.join(VOICE_DIR, f))
    )
    with open(MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(files, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(f"voice/manifest.json: {len(files)} file(s)")
    for f in files:
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
