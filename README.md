# douyin2txt — 抖音主页视频批量转文案工具

给一个抖音主页链接，自动把该号**全部作品**下载下来，提取**文案文字**，存成 Markdown，然后删除视频（不保留）。

支持两种提取模式：

| 模式 | 适用 | 提取内容 |
|------|------|----------|
| **语音模式**（默认） | 口播/讲解类视频 | faster-whisper 本地 ASR 转录语音 |
| **OCR 模式**（`--ocr`） | 文字卡/金句/图文轮播视频 | 抽帧 + easyocr 识别画面文字 |

---

## 功能

- 📥 **批量下载**：用 [f2](https://github.com/Johnserf-Seed/f2) 抓取主页全部作品（mp4 + 原文案）
- 📝 **标题当文件名**：每个视频产出一个同名 `.md`
- 🎙️ **语音转文字**：faster-whisper 本地 CPU 转录（无需 GPU、无需联网 API）
- 🖼️ **画面转文字**（OCR 模式）：定时抽帧 → 感知哈希去重 → easyocr 识别
- 🗑️ **自动清理**：转完即删视频（和抽帧图片），不留垃圾
- 🇨🇳 **简体输出**：可搭配 opencc 把繁体转录批量转简体
- ⏭️ **断点续跑**：已存在的 md 自动跳过，`--force` 可强制重做

---

## 安装

```bash
pip install f2 faster-whisper opencc-python-reimplemented
# OCR 模式额外需要：
pip install easyocr opencv-python
# 需要 ffmpeg（抽音频/抽帧），并加入 PATH
```

## 配置 cookie

f2 下载需要登录 cookie。复制 `douyin_cookie.example.yaml` 为 `douyin_cookie.yaml`，
把 `cookie:` 字段填成你自己浏览器登录抖音后的 cookie 字符串（F12 → 网络 → 任意请求 → 请求头里的 Cookie）。

> ⚠️ `douyin_cookie.yaml` 含账号凭证，已在 `.gitignore` 中忽略，**切勿提交**。

---

## 使用方法

### 1. 语音模式（口播类视频）

```bash
python douyin2txt.py \
  -u "https://www.douyin.com/user/MS4wLjABAAAA..." \
  -c douyin_cookie.yaml \
  --download-dir "D:\dl\douyin_xxx" \
  --out-dir "D:\out\md_xxx" \
  --model small --language zh
```

### 2. OCR 模式（文字卡/金句视频）

```bash
python douyin2txt.py \
  -u "https://www.douyin.com/user/MS4wLjABAAAA..." \
  -c douyin_cookie_ocr.yaml \
  --ocr --frame-interval 3 \
  --download-dir "D:\dl\douyin_xxx" \
  --out-dir "D:\out\md_xxx"
```

### 参数说明

| 参数 | 说明 | 默认 |
|------|------|------|
| `-u, --url` | 抖音主页链接（含 sec_uid） | 必填（除非 `--skip-download`） |
| `-c, --config` | f2 配置文件（含 cookie） | `douyin_cookie.yaml` |
| `--download-dir` | 视频临时下载目录（转完删） | 必填 |
| `--out-dir` | 最终 md 输出目录 | 必填 |
| `--model` | ASR 模型 `tiny/base/small/medium/large-v3` | `small` |
| `--language` | 转录语言 | `zh` |
| `--ocr` | 开启 OCR 画面识别模式（代替语音） | 关 |
| `--frame-interval` | OCR 抽帧间隔（秒） | `3` |
| `--skip-download` | 跳过下载，只处理已下好的视频 | 关 |
| `--keep-video` | 转完保留视频（默认删除） | 关 |
| `--force` | 覆盖已存在的 md | 关 |

### 转简体（可选）

whisper 转录默认出繁体，用 opencc 批量转：

```python
from pathlib import Path
from opencc import OpenCC
cc = OpenCC('t2s')
for f in Path(r'D:\out\md_xxx').rglob('*.md'):
    f.write_text(cc.convert(f.read_text(encoding='utf-8')), encoding='utf-8')
```

---

## 输出格式

每个视频一个 `.md`：

```markdown
# 视频标题

## 原文案
（抖音帖子的文字描述）

## 口播转录        ← 语音模式
（语音识别的全文）

## 画面文字        ← OCR 模式
（识别出的画面文字）
```

---

## 小贴士

- **同名标题冲突**：有些号每条视频标题都一样，按标题命名会互相覆盖导致丢视频。
  把配置里 `naming` 改成 `"{aweme_id}_{desc}"`（用作品ID区分）即可拿全。OCR 示例配置已这么做。
- **主页链接**：必须是带 `sec_uid`（`MS4wLj...` 那串）的完整主页链接，纯抖音号不行。
  可用分享短链 `https://v.douyin.com/xxx` 跳转后拿到。
- **翻页等待**：f2 每翻一页会强制等待约 30 秒，作品多的号下载阶段需要耐心，不要以为它卡死。
- **ffmpeg 中文路径**：工具内部已处理（复制成临时 ASCII 名再调用 ffmpeg），无需担心 `#`/emoji/中文文件名。

## 依赖

- [f2](https://github.com/Johnserf-Seed/f2) — 抖音下载
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — 本地 ASR
- [easyocr](https://github.com/JaidedAI/EasyOCR) — 画面文字识别
- [opencc](https://github.com/yichen0831/opencc-python) — 繁简转换
- ffmpeg — 音视频处理
