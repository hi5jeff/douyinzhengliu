#!/usr/bin/env python3
"""
douyin2txt — 抖音主页视频批量转文本工具

流程：
  1. f2 下载该主页全部视频（视频标题作文件名）+ 文案
  2. 对每个 mp4 做 ASR（faster-whisper，本地 CPU）得到口播转录
  3. 每个视频输出一个 .md（标题 + 原文案 + 口播转录）到目标目录
  4. 转录成功后删除该视频（不保留）

用法：
  python douyin2txt.py -u "<主页链接>" -c douyin_cookie.yaml \
      --download-dir "D:\\BaiduNetdiskDownload\\douyin_65932275658" \
      --out-dir "D:\\BaiduNetdiskDownload\\live_md2\\douyin_65932275658"

  # 只转录已下好的视频、跳过 f2 下载：加 --skip-download
  # 保留视频不删：加 --keep-video
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

VIDEO_EXTS = {'.mp4', '.mkv', '.mov', '.webm', '.flv', '.avi', '.m4v', '.ts'}

# ── OCR（抽帧 → 去重 → easyocr）─────────────────────────

_OCR_READER = None

def get_ocr_reader():
    global _OCR_READER
    if _OCR_READER is None:
        import easyocr
        print('🧠 加载 easyocr (ch_sim+en, cpu)')
        _OCR_READER = easyocr.Reader(['ch_sim', 'en'], gpu=False, verbose=False)
    return _OCR_READER


def _phash(path: Path):
    import cv2
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None
    img = cv2.resize(img, (16, 16))
    return img > img.mean()


def ocr_video(video: Path, frame_interval: float) -> str:
    """抽帧（每 frame_interval 秒 1 帧）→ 感知哈希去重 → easyocr 识别，返回拼接文字。"""
    tmp = Path(tempfile.gettempdir())
    tmp_mp4 = tmp / f'ocr_{uuid.uuid4().hex}{video.suffix}'
    frames_dir = tmp / f'frames_{uuid.uuid4().hex}'
    frames_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(video, tmp_mp4)
    try:
        subprocess.run(
            ['ffmpeg', '-y', '-i', str(tmp_mp4),
             '-vf', f'fps=1/{frame_interval}', '-loglevel', 'error',
             str(frames_dir / 'f_%04d.png')],
            check=True,
        )
        frames = sorted(frames_dir.glob('*.png'))
        if not frames:
            return ''
        # 感知哈希去重：相邻帧差异小于阈值则跳过
        keep = []
        last_h = None
        for f in frames:
            h = _phash(f)
            if h is None:
                continue
            if last_h is None or (h != last_h).sum() > 12:
                keep.append(f)
                last_h = h
        reader = get_ocr_reader()
        parts = []
        for f in keep:
            res = reader.readtext(str(f), detail=0, paragraph=True)
            txt = ' '.join(res).strip()
            if txt:
                parts.append(txt)
        return '\n\n'.join(parts).strip()
    finally:
        tmp_mp4.unlink(missing_ok=True)
        shutil.rmtree(frames_dir, ignore_errors=True)


# ── f2 下载 ──────────────────────────────────────────────

def run_f2(url: str, config: Path, download_dir: Path) -> None:
    """调用 f2 下载主页全部作品。config 里已含 cookie / mode=post / naming 等。"""
    download_dir.mkdir(parents=True, exist_ok=True)
    cmd = ['f2', 'dy', '-c', str(config), '-u', url, '-p', str(download_dir)]
    print(f'⬇  f2 下载：{url}')
    print('   ' + ' '.join(cmd))
    # f2 自带进度输出，直接透传
    subprocess.run(cmd, check=False)


# ── ASR ─────────────────────────────────────────────────

def find_videos(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob('*') if p.is_file() and p.suffix.lower() in VIDEO_EXTS)


def extract_audio(video: Path) -> Path:
    """复制成临时 ASCII 名后抽 16k 单声道 wav，规避 ffmpeg 中文/#/emoji 文件名问题。返回 wav 路径。"""
    tmp = Path(tempfile.gettempdir())
    tmp_mp4 = tmp / f'dy_{uuid.uuid4().hex}{video.suffix}'
    wav = tmp / f'dy_{uuid.uuid4().hex}.wav'
    shutil.copy2(video, tmp_mp4)
    try:
        subprocess.run(
            ['ffmpeg', '-y', '-i', str(tmp_mp4), '-vn',
             '-acodec', 'pcm_s16le', '-ar', '16000', '-ac', '1',
             '-loglevel', 'error', str(wav)],
            check=True,
        )
    finally:
        tmp_mp4.unlink(missing_ok=True)
    return wav


_MODEL = None

def get_model(size: str):
    global _MODEL
    if _MODEL is None:
        from faster_whisper import WhisperModel
        print(f'🧠 加载 faster-whisper 模型：{size} (cpu/int8)')
        _MODEL = WhisperModel(size, device='cpu', compute_type='int8')
    return _MODEL


def transcribe(wav: Path, model_size: str, language: str) -> str:
    model = get_model(model_size)
    segs, _ = model.transcribe(str(wav), language=language, beam_size=5)
    return ''.join(s.text for s in segs).strip()


# ── 每个视频：转录 → 写 md → 删视频 ──────────────────────

def read_desc(video: Path) -> str:
    """f2 会为每个视频存一个同名 *_desc.txt 文案。视频名形如 <标题>_video.mp4，文案为 <标题>_desc.txt。"""
    stem = video.stem
    if stem.endswith('_video'):
        base = stem[:-len('_video')]
    else:
        base = stem
    desc_file = video.with_name(base + '_desc.txt')
    if desc_file.exists():
        try:
            return desc_file.read_text(encoding='utf-8').strip()
        except Exception:
            return ''
    return ''


def title_of(video: Path) -> str:
    stem = video.stem
    return stem[:-len('_video')] if stem.endswith('_video') else stem


def process_video(video: Path, out_dir: Path, model_size: str, language: str,
                  keep_video: bool, force: bool,
                  ocr: bool = False, frame_interval: float = 3.0) -> str:
    """返回状态字符串：ok / skip / fail。"""
    title = title_of(video)
    md_path = out_dir / (title + '.md')

    if md_path.exists() and not force:
        print(f'⏭  跳过（已存在）：{md_path.name}')
        return 'skip'

    wav = None
    try:
        desc = read_desc(video)
        if ocr:
            text = ocr_video(video, frame_interval)
            section = '## 画面文字\n'
        else:
            wav = extract_audio(video)
            text = transcribe(wav, model_size, language)
            section = '## 口播转录\n'

        parts = [f'# {title}\n']
        if desc:
            parts.append('## 原文案\n\n' + desc + '\n')
        parts.append(section + '\n' + (text if text else '（未识别到内容）') + '\n')
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text('\n'.join(parts), encoding='utf-8')
        print(f'✅ {md_path.name}  ({len(text)} 字)')

        if not keep_video:
            video.unlink(missing_ok=True)
            # 顺带删掉 f2 的 desc/其它同名附属文件
            for sib in video.parent.glob(glob_escape(title) + '*'):
                if sib.suffix.lower() in {'.txt', '.jpg', '.png', '.mp3', '.webp'}:
                    sib.unlink(missing_ok=True)
            print(f'🗑  已删视频：{video.name}')
        return 'ok'

    except Exception as e:
        print(f'❌ 失败：{video.name} — {e}')
        return 'fail'
    finally:
        if wav is not None:
            wav.unlink(missing_ok=True)


def glob_escape(s: str) -> str:
    # 转义 glob 特殊字符，避免标题里的 [ ] 等误伤
    for ch in '[]?*':
        s = s.replace(ch, '[' + ch + ']')
    return s


# ── main ─────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description='抖音主页视频批量转文本（下载→ASR→md→删视频）')
    ap.add_argument('-u', '--url', help='抖音主页链接（--skip-download 时可省略）')
    ap.add_argument('-c', '--config', default='douyin_cookie.yaml',
                    help='f2 配置文件（含 cookie），默认 douyin_cookie.yaml')
    ap.add_argument('--download-dir', required=True, help='视频下载目录（临时存放，转完删）')
    ap.add_argument('--out-dir', required=True, help='最终 md 输出目录')
    ap.add_argument('--model', default='small',
                    choices=['tiny', 'base', 'small', 'medium', 'large-v3'],
                    help='ASR 模型大小，默认 small')
    ap.add_argument('--language', default='zh', help='转录语言，默认 zh')
    ap.add_argument('--skip-download', action='store_true', help='跳过 f2 下载，只转已下好的视频')
    ap.add_argument('--keep-video', action='store_true', help='转完保留视频（默认删除）')
    ap.add_argument('--force', action='store_true', help='覆盖已存在的 md')
    ap.add_argument('--ocr', action='store_true',
                    help='OCR 模式：抽帧识别画面文字，不做语音转录（适合文字卡/金句视频）')
    ap.add_argument('--frame-interval', type=float, default=3.0,
                    help='OCR 抽帧间隔秒数，默认 3')
    args = ap.parse_args()

    download_dir = Path(args.download_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 下载
    if not args.skip_download:
        if not args.url:
            print('❌ 需要 -u 主页链接（或用 --skip-download 只转录）')
            sys.exit(1)
        if not Path(args.config).exists():
            print(f'❌ 找不到配置文件：{args.config}')
            sys.exit(1)
        run_f2(args.url, Path(args.config), download_dir)

    # 2. 逐个转录
    videos = find_videos(download_dir)
    if not videos:
        print('📭 下载目录里没有视频')
        return
    total = len(videos)
    print(f'\n🎬 待处理视频：{total} 个 → 输出到 {out_dir}\n' + '=' * 50)

    ok = skip = fail = 0
    for i, v in enumerate(videos, 1):
        print(f'[{i}/{total}] {v.name}')
        r = process_video(v, out_dir, args.model, args.language,
                          args.keep_video, args.force,
                          ocr=args.ocr, frame_interval=args.frame_interval)
        ok += r == 'ok'; skip += r == 'skip'; fail += r == 'fail'

    print('\n' + '=' * 50)
    print(f'✅ 完成：成功 {ok}，跳过 {skip}，失败 {fail}，共 {total}')
    print(f'📂 文本目录：{out_dir}')


if __name__ == '__main__':
    main()
