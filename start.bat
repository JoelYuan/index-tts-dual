@echo off

:: 检查是否安装了 Python
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Python 未安装，请先安装 Python 3.8+。
    pause
    exit /b 1
)

:: 检查虚拟环境是否存在
if not exist .venv (
    echo 创建虚拟环境...
    python -m venv .venv
    if %ERRORLEVEL% NEQ 0 (
        echo 创建虚拟环境失败。
        pause
        exit /b 1
    )
    echo 虚拟环境创建成功。
)

:: 激活虚拟环境
call .venv\Scripts\activate.bat
if %ERRORLEVEL% NEQ 0 (
    echo 激活虚拟环境失败。
    pause
    exit /b 1
)

:: 安装依赖
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo 安装依赖失败。
    pause
    exit /b 1
)

:: 检查模型文件
if not exist checkpoints\bigvgan_generator.pth (
    echo 警告: 未找到 bigvgan_generator.pth 文件。
    echo 请从 IndexTTS 官方仓库下载模型文件并放在 checkpoints 目录下。
)

if not exist checkpoints\bpe.model (
    echo 警告: 未找到 bpe.model 文件。
    echo 请从 IndexTTS 官方仓库下载模型文件并放在 checkpoints 目录下。
)

if not exist checkpoints\gpt.pth (
    echo 警告: 未找到 gpt.pth 文件。
    echo 请从 IndexTTS 官方仓库下载模型文件并放在 checkpoints 目录下。
)

if not exist checkpoints\config.yaml (
    echo 警告: 未找到 config.yaml 文件。
    echo 请从 IndexTTS 官方仓库下载模型文件并放在 checkpoints 目录下。
)

:: 启动应用
python dual_audio_generator.py
if %ERRORLEVEL% NEQ 0 (
    echo 应用启动失败。
    pause
    exit /b 1
)

pause
