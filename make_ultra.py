#!/usr/bin/env python3
"""Ultra mini Player（一番軽いプレイヤーの形）の生成。単体版。

話者はMuseの声（自分のアシスタントの声）だけ。声ファイルも
外部エンジンも同梱しない。生成はMuse標準の tts を使う。

使い方:
  python3 make_ultra.py --text-file reply.txt --out card.html --history-id <ID>
"""
import argparse, base64, hashlib, json, os, re, subprocess, sys, tempfile, threading, wave
from array import array
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache"
TTS = "/opt/hatch/bin/tts"

def split_chunks(text, max_chars=40):
    s = (text or "").strip()
    if not s:
        return []
    raw = [x.strip() for x in re.split(r"(?<=[。！？!?\n])\s*", s) if x.strip()]
    chunks = []
    for sent in raw:
        if len(sent) <= max_chars:
            chunks.append(sent); continue
        buf = ""
        for part in re.split(r"(?<=、)", sent):
            if buf and len(buf) + len(part) > max_chars:
                chunks.append(buf); buf = part
            else:
                buf += part
        if buf: chunks.append(buf)
    return chunks

def cache_path(text):
    key = hashlib.sha1(f"muse-voice|1.0|{text}".encode()).hexdigest()
    return CACHE / f"{key}.wav"

def generate(chunk):
    out = cache_path(chunk)
    if out.exists():
        return out
    CACHE.mkdir(exist_ok=True)
    tmp = CACHE / f"{out.stem}.{os.getpid()}.{threading.get_ident()}.tmp.wav"
    try:
        with tempfile.TemporaryDirectory() as td:
            mp3 = Path(td) / "chunk.mp3"
            subprocess.run([TTS, "speak", "--language", "ja",
                            "--output", str(mp3), "--text-stdin"],
                           input=chunk.encode(), check=True, capture_output=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3),
                            "-ac", "1", "-ar", "24000", str(tmp)], check=True)
        tmp.replace(out)
    finally:
        tmp.unlink(missing_ok=True)
    return out

def data_url(wav_path, fmt="mp3"):
    if fmt == "opus":
        cmd = ["ffmpeg", "-v", "error", "-i", str(wav_path),
               "-codec:a", "libopus", "-b:a", "24k", "-f", "ogg", "-"]
        mime = "audio/ogg;codecs=opus"
    else:
        cmd = ["ffmpeg", "-v", "error", "-i", str(wav_path),
               "-codec:a", "libmp3lame", "-b:a", "32k", "-f", "mp3", "-"]
        mime = "audio/mpeg"
    out = subprocess.run(cmd, check=True, capture_output=True).stdout
    return f"data:{mime};base64," + base64.b64encode(out).decode()

def peaks(wav_paths, n=136):
    # 全サンプルをリストに展開せず、塊ごとに読みながら136区間の最大値だけ残す（表示側で幅に合わせて束ねる）
    total = 0
    for p in wav_paths:
        with wave.open(str(p)) as w:
            if w.getsampwidth() == 2:
                total += w.getnframes() * w.getnchannels()
    if not total:
        return [0.3] * n
    bucket = max(1, -(-total // n))
    raw = [0] * n
    pos = 0
    for p in wav_paths:
        with wave.open(str(p)) as w:
            if w.getsampwidth() != 2:
                continue
            while True:
                frames = w.readframes(8192)
                if not frames:
                    break
                arr = array("h")
                arr.frombytes(frames[:len(frames) // 2 * 2])
                if sys.byteorder == "big":
                    arr.byteswap()
                off = 0
                while off < len(arr):
                    idx = min(n - 1, pos // bucket)
                    take = min(len(arr) - off, (idx + 1) * bucket - pos)
                    seg = arr[off:off + take]
                    peak = max(max(seg), -min(seg))
                    if peak > raw[idx]:
                        raw[idx] = peak
                    pos += take
                    off += take
    return [round(min(1.0, (v / 32768) * 1.4), 3) for v in raw]


MAX_CARD_BYTES = 1_000_000

def ensure_size(html):
    size = len(html.encode("utf-8"))
    if size > MAX_CARD_BYTES:
        raise SystemExit(
            f"カードが上限1MBを超えています（{size:,}バイト）。"
            "文を短くするか、--format opus を試してください。")
    return size

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text-file", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--history-id", required=True)
    ap.add_argument("--format", default="mp3", choices=["mp3", "opus"])
    a = ap.parse_args()
    text = a.text_file.read_text(encoding="utf-8").strip()
    chunks = split_chunks(text)
    if not chunks:
        raise SystemExit("テキストが空です。喋らせる文を書いてください。")
    unique = list(dict.fromkeys(chunks))
    with ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(generate, unique))
    wavs = [cache_path(c) for c in chunks]
    html = (ROOT / "assets/card-template-ultra.html").read_text(encoding="utf-8")
    html = (html.replace("__CHUNKS__", json.dumps([data_url(p, a.format) for p in wavs]))
                .replace("__PEAKS__", json.dumps(peaks(wavs)))
                .replace("__HID__", json.dumps(a.history_id)))
    ensure_size(html)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(html, encoding="utf-8")
    print(a.out, len(html), "chunks", len(chunks), "speaker muse-voice")

if __name__ == "__main__":
    main()
