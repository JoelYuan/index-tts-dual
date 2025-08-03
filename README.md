# IndexTTS 双音频生成器

IndexTTS 双音频生成器是一个基于 IndexTTS 的工具，可以同时生成两个人声的音频文件。该工具允许用户上传两个不同的参考音频，并输入两个不同的文本，顺序生成两个不同人声的语音输出。

## 功能特点

- 支持两个独立的文本输入和参考音频上传
- 顺序生成两个人声的音频文件
- 提供多种高级参数调节（采样方式、温度、top_p、top_k等）
- 支持普通推理和批次推理两种模式
- 直观的 WebUI 界面

## 环境要求

- Python 3.8+ 
- PyTorch 1.10+ 
- CUDA 11.0+ (可选，用于加速)

## 安装说明

1. 克隆仓库
```bash
https://github.com/yourusername/index-tts-dual.git
cd index-tts-dual
```

2. 创建虚拟环境
```bash
conda create -n index-tts-dual python=3.10
conda activate index-tts-dual
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 下载模型文件

请从 [IndexTTS 官方仓库](https://github.com/thuhcsi/index-tts) 下载预训练模型，并将其放在 `checkpoints` 目录下。

## 使用方法

1. 启动应用
```bash
python dual_audio_generator.py
```

2. 在浏览器中打开

访问 `http://127.0.0.1:7861` 即可使用 WebUI 界面。

3. 使用步骤
- 上传两个参考音频（第一人声和第二人声）
- 输入两个不同的文本
- 选择推理模式（普通推理或批次推理）
- 点击"顺序生成两个语音"按钮
- 等待生成完成后，即可播放或下载生成的音频

## 参数说明

### 推理模式
- 普通推理：适合短句生成
- 批次推理：更适合长句，性能翻倍

### GPT2 采样设置
- do_sample: 是否进行采样
- temperature: 控制采样的随机性，值越大越随机
- top_p: 核采样概率阈值
- top_k: 采样候选数量
- num_beams: 波束搜索数量
- repetition_penalty: 控制重复生成的惩罚力度
- length_penalty: 控制生成文本长度的惩罚力度

### 分句设置
- 分句最大Token数：控制每个分句的长度
- 分句分桶的最大容量：批次推理时一批次包含的分句数

## 注意事项

1. 确保已正确下载并放置模型文件
2. 对于长文本，建议使用批次推理模式
3. 调整参数时，建议逐步微调以获得最佳效果
4. 生成音频的质量受参考音频和输入文本的影响

## 许可证

本项目基于 Apache License 2.0 许可证开源。
