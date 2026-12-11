# Paper PDF Toolkit

论文与 PDF 处理工具集。代码、数据和运行结果都在这个仓库里。

原来的 GitHub 仓库仍然保留，各自的提交历史在那里：

| 目录 | 内容 | 原仓库 |
|---|---|---|
| `paper-insight/` | 论文分析流水线 | https://github.com/yang-zhuang/paper-insight |
| `pdf-structural/` | PDF 结构抽取 | https://github.com/yang-zhuang/pdf-structural |
| `pdf-ocr-toolkit/` | PaddleOCR-VL OCR 工具包，支持 MongoDB 状态管理 | https://github.com/yang-zhuang/pdf-ocr-toolkit |
| `pdf-information-extract-workbench/` | 论文大纲与信息抽取实验，此前未纳入版本管理 | — |
| `acl-anthology-downloader/` | ACL Anthology 论文下载器 | https://github.com/yang-zhuang/acl-anthology-downloader |

## 目录约定

- `data/`、`output/`、`papers_output/`、`output_assets/`、`results/`、`*.jsonl` 等数据文件已提交入库。
- `.env`（含密钥）和 `.claude/`、`.idea/` 配置不入库。
- 子项目原来各自的 `.git` 已移除；需要查历史请到上表的原仓库。

## 来源说明

- `pdf-parser-workbench` 顶层旧脚本是失效的过渡包装层，已删除；有效代码是 `pdf-ocr-toolkit/`。
- `pdf-workbanch` 是旧解压存档目录，已删除；有效的 `acl-anthology-downloader/` 已移到本仓库。
