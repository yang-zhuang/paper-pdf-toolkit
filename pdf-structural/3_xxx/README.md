# 论文信息提取工具

从论文引言（introduction）中自动提取研究问题和解决方案。

## 功能特点

✅ **断点续传** - 自动跳过已处理的文件，支持中断后继续
✅ **并行处理** - 支持多 worker 并行处理，提高效率
✅ **完整提取** - 一次性处理完整引言，不分块
✅ **结构化输出** - 包含 XML 标签的格式化结果

## 使用方法

### 1. 基本使用（启用断点续传）

```bash
cd 3_xxx
python main.py
```

默认会：
- 从 `../papers_output` 读取所有论文的 `introduction.txt`
- 自动跳过已处理的文件（断点续传）
- 使用 5 个并行 worker

### 2. 自定义参数

```bash
# 指定输入目录
python main.py --input /path/to/papers_output

# 处理 abstract 章节
python main.py --section abstract

# 使用 10 个并行 worker
python main.py --workers 10

# 使用自定义 prompt 模板
python main.py --prompt prompts/custom_prompt.txt
```

### 3. 强制重新处理所有文件

```bash
# 不启用断点续传，强制重新处理所有文件
python main.py --no-resume
```

### 4. 清理提取结果

```bash
# 查看将要删除的文件（安全模式）
python clean_extractions.py --dry-run

# 实际删除提取结果
python clean_extractions.py --execute
```

## 输出格式

结果保存在：`papers_output/{论文标题}/extractions/introduction/result.txt`

输出包含：
- **问题-解决方案对** - 识别所有研究问题和对应的解决方案
- **XML 标签** - `<Problem>` 和 `<Solution>` 标签便于程序处理
- **详细分析** - 叙事逻辑判断、关键词提取、贡献验证

## 示例输出

```
**🔍 【引言逻辑扫描报告】**

- **第二步：多目标"因果对"定位**
  - 📌 **因果对 1**
    - 💥 **痛点 (Problem)**：
      - 关键词：However
      - 原文关键句："[...]"
    - 💡 **方案 (Solution)**：
      - 关键词：we introduce
      - 原文关键句："[...]"

- **🧠 终极闭环总结 (正则提取友好区)**
  - 为了解决 <Problem>LLMs 在比喻语言理解方面的困难</Problem> 的问题，
    本文提出了 <Solution>(RSA)² 框架</Solution>。
```

## 断点续传说明

### 工作原理

1. 检查每个论文的 `extractions/introduction/result.txt` 是否存在
2. 如果文件存在且非空，跳过该文件
3. 只处理未完成或失败的文件

### 使用场景

- **程序中断后继续** - 如果程序被中断，重新运行会自动跳过已处理的文件
- **分批处理** - 可以随时停止，稍后继续
- **失败重试** - 只重新处理失败的文件

### 禁用断点续传

如果需要强制重新处理所有文件（例如更新了 prompt 模板），使用：

```bash
python main.py --no-resume
```

## 常见问题

### Q: 如何查看处理进度？
A: 程序会实时显示进度条，包括成功、失败、跳过的文件数量。

### Q: 处理速度慢怎么办？
A: 可以增加并行 worker 数量：`python main.py --workers 10`

### Q: 如何只处理某个特定论文？
A: 使用 `--input` 参数指定该论文的目录：
```bash
python main.py --input "../papers_output/论文标题"
```

### Q: 部分文件处理失败怎么办？
A: 直接重新运行程序，失败的文件会自动重试（已成功的文件会被跳过）

## 文件说明

- `main.py` - 主程序，提取研究问题和解决方案
- `clean_extractions.py` - 清理工具，删除提取结果
- `prompts/extract_research_problem_and_solution_from_intro.txt` - Prompt 模板

## 环境要求

- Python 3.8+
- openai SDK
- python-dotenv
- tqdm

安装依赖：
```bash
pip install openai python-dotenv tqdm
```

## 配置

在项目根目录的 `.env` 文件中配置大模型 API：

```env
BASE_URL=http://localhost:8000/v1
API_KEY=EMPTY
MODEL_NAME=Qwen3-8B-AWQ
MAX_TOKENS=10000
TEMPERATURE=0.7
TOP_P=0.8
TOP_K=20
```
