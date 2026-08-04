# Active Session State

## Current task
抖音号 65932275658 全部视频下载 + 标题当文件名 + ASR 转文字。
主页: https://www.douyin.com/user/MS4wLjABAAAAT_Xv34BUzX2QZrTH9tJj30qdKdOnTiVsV9I7n4fc4306bA6E6nN_TF48uGSkTJTi
sec_uid = MS4wLjABAAAAT_Xv34BUzX2QZrTH9tJj30qdKdOnTiVsV9I7n4fc4306bA6E6nN_TF48uGSkTJTi
下载目标目录: D:\BaiduNetdiskDownload\douyin_65932275658\
授权: 用户确认 OK。

## Plan
1. pip install f2, 试下载单个作品验证链路
2. f2 下载全部作品 (mp4 + 文案), 文件名=视频标题
3. 复用 video2txt.py 逻辑做 ASR (faster-whisper, small, zh) → 同名 .txt
4. 做成一个批量工具脚本 douyin_dl_txt

## 验证结论 (全通过)
- f2 + 用户 cookie 下载成功, 文件名=视频标题, desc 文案也存
- ASR faster-whisper small/zh 转录质量高 (5分钟视频全文转出)
- 坑: ffmpeg 打不开中文/#/emoji 文件名 → 处理前复制成临时 ASCII 名

## 最终需求
- 做工具 douyin2txt.py: f2下载全部 → ASR转录 → md存 live_md2 → 删视频
- 导出文本后视频删除不保留
- 文本(md)存到 D:\BaiduNetdiskDownload\live_md2\douyin_65932275658\
- cookie 配置改名 douyin_cookie.yaml 并 gitignore (勿提交 cookie)

## Status
工具已提交 (commit aedc67f).

### 号1 (65932275658) — 已完成
30 视频, 成功 30, 失败 0. md 在 live_md2\douyin_65932275658 (30个). 视频已全删.
注: 转录出的是繁体 (whisper 特性), 用户如需简体可 opencc 批量转.

### 号2 (洛神传媒系列) — 运行中
主页: MS4wLjABAAAA6TpbPajvuXx8-Xs0yHEbUhmfMniVHg1FvXObhSHY4T_1ddw12O-S7UqTx4U30yV1
PID: .logs\douyin2txt_user2.pid (启动 38260)
日志: .logs\douyin2txt_user2.log / .err
下载→ D:\BaiduNetdiskDownload\douyin_user2 ; md→ live_md2\douyin_user2
监督中: f2 下载阶段进行中
