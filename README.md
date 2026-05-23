# AutoFlow - AI 自动化工作流引擎

基于 AI Agent 的智能自动化工作流系统，能够将自然语言任务分解为可执行的工作流，并自动完成。

## 核心功能

- **任务分解**：将复杂任务自动拆解为多个子任务
- **智能调度**：根据任务依赖关系自动编排执行顺序
- **工具调用**：内置文件操作、网络请求、数据处理等工具
- **错误恢复**：自动重试失败任务，支持断点续传
- **工作流模板**：预置常用工作流模板，开箱即用

## 快速开始

```bash
pip install -r requirements.txt
python main.py
```

## 使用示例

```bash
# 运行默认工作流
python main.py --workflow demo

# 从自然语言创建工作流
python main.py --prompt "帮我整理下载目录，按文件类型分类，并生成统计报告"

# 运行指定工作流
python main.py --workflow file_organizer
```

## 内置工作流

| 工作流 | 说明 |
|--------|------|
| file_organizer | 按文件类型自动整理目录 |
| data_cleaner | 数据清洗与格式转换 |
| report_generator | 自动生成数据分析报告 |
| code_reviewer | 代码质量检查与建议 |

## 项目结构

```
AutoFlow/
├── main.py              # 主程序入口
├── agent/
│   ├── core.py          # AI Agent 核心逻辑
│   └── memory.py        # 任务记忆管理
├── tools/
│   ├── file_ops.py      # 文件操作工具
│   ├── web_tools.py     # 网络工具
│   └── data_tools.py    # 数据处理工具
├── workflows/
│   └── templates.py     # 工作流模板
└── requirements.txt
```

## 技术栈

- Python 3.10+
- MiMo API (大模型推理)
- asyncio (异步执行)
