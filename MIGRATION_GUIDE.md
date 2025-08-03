# IndexTTS 双音频生成器迁移指南

本指南将帮助您将双音频生成器项目从原始 IndexTTS 项目中迁移出来，并确保其能够独立运行。

## 项目结构

迁移后的项目结构如下：
```
index-tts-dual/
├── checkpoints/
│   └── README.md
├── dual_audio_generator.py
├── README.md
├── requirements.txt
└── MIGRATION_GUIDE.md
```

## 代码调整

您需要对 `dual_audio_generator.py` 文件进行以下调整，以确保其能够在新项目中正确运行：

### 1. 调整导入路径

原始代码中使用了绝对路径导入 indextts 模块，您需要将其修改为相对路径或安装 indextts 作为依赖包。

**原始代码：**
```python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
sys.path.append(os.path.join(current_dir, "indextts"))
```

**修改为：**
```python
# 选项 1: 安装 indextts 作为依赖包
# 请参考原始项目的安装指南

# 选项 2: 使用相对路径
# 如果您将 indextts 目录复制到了新项目中
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
```

### 2. 调整模型路径

确保代码能够正确找到模型文件。默认情况下，模型文件应放在 `checkpoints` 目录下。

**原始代码：**
```python
parser.add_argument("--model_dir", type=str, default="checkpoints", help="Model checkpoints directory")
```

**建议保持不变**，但确保 `checkpoints` 目录中包含所有必需的模型文件。

### 3. 调整工具路径

原始代码中导入了 `tools.i18n.i18n` 模块，您需要确保此模块能够被正确导入。

**原始代码：**
```python
from tools.i18n.i18n import I18nAuto
```

**修改为：**
```python
# 选项 1: 安装必要的依赖
# 选项 2: 注释或移除国际化相关代码
# 如果不需要国际化支持，可以暂时注释掉以下代码
# from tools.i18n.i18n import I18nAuto
# i18n = I18nAuto(language="zh_CN")
```

## 依赖安装

1. 创建并激活虚拟环境
```bash
conda create -n index-tts-dual python=3.10
conda activate index-tts-dual
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

## 模型下载

请从 [IndexTTS 官方仓库](https://github.com/thuhcsi/index-tts) 下载预训练模型，并将其放在 `checkpoints` 目录下。

## 运行应用

完成上述调整后，您可以通过以下命令运行应用：
```bash
python dual_audio_generator.py
```

## 常见问题

### 1. 找不到 indextts 模块

请确保您已正确安装 indextts 模块，或已将其复制到新项目中并调整了导入路径。

### 2. 模型文件找不到

请确保所有必需的模型文件都已放置在 `checkpoints` 目录下。

### 3. 其他依赖问题

如果遇到其他依赖问题，请参考原始 IndexTTS 项目的文档，或尝试安装缺失的依赖包。

## 联系方式

如果您在迁移过程中遇到问题，请提交 issue 或联系项目维护者。
