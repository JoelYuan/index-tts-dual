import os
import sys
import threading
import time
import pandas as pd
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
sys.path.append(os.path.join(current_dir, "indextts"))

import argparse
parser = argparse.ArgumentParser(description="IndexTTS Dual Audio Generator")
parser.add_argument("--verbose", action="store_true", default=False, help="Enable verbose mode")
parser.add_argument("--port", type=int, default=7861, help="Port to run the web UI on")
parser.add_argument("--host", type=str, default="127.0.0.1", help="Host to run the web UI on")
parser.add_argument("--model_dir", type=str, default="checkpoints", help="Model checkpoints directory")
parser.add_argument("--device", type=str, default="cuda", choices=["cpu", "cuda"], help="Device to use (cpu or cuda)")
cmd_args = parser.parse_args()

if not os.path.exists(cmd_args.model_dir):
    print(f"Model directory {cmd_args.model_dir} does not exist. Please download the model first.")
    sys.exit(1)

for file in [
    "bigvgan_generator.pth",
    "bpe.model",
    "gpt.pth",
    "config.yaml",
]:
    file_path = os.path.join(cmd_args.model_dir, file)
    if not os.path.exists(file_path):
        print(f"Required file {file_path} does not exist. Please download it.")
        sys.exit(1)

import gradio as gr

from indextts.infer import IndexTTS
from tools.i18n.i18n import I18nAuto

i18n = I18nAuto(language="zh_CN")
MODE = 'local'

try:
    tts = IndexTTS(
        model_dir=cmd_args.model_dir,
        cfg_path=os.path.join(cmd_args.model_dir, "config.yaml"),
        device=cmd_args.device
    )
    print(f"成功加载模型，使用设备: {tts.device}")
    print(f"半精度模式: {tts.is_fp16}")
except Exception as e:
    print(f"模型加载失败: {e}")
    print("尝试使用CPU模式加载...")
    tts = IndexTTS(
        model_dir=cmd_args.model_dir,
        cfg_path=os.path.join(cmd_args.model_dir, "config.yaml"),
        device="cpu"
    )
    print(f"成功加载模型，使用设备: {tts.device}")
    print(f"半精度模式: {tts.is_fp16}")


os.makedirs("outputs/tasks",exist_ok=True)
os.makedirs("prompts",exist_ok=True)

def gen_audio(prompt, text, infer_mode, max_text_tokens_per_sentence=120, sentences_bucket_max_size=4,
                do_sample=True, top_p=0.8, top_k=30, temperature=1.0,
                length_penalty=0.0, num_beams=3, repetition_penalty=10.0, max_mel_tokens=600,
                progress=gr.Progress()):
    output_path = os.path.join("outputs", f"spk_{int(time.time())}.wav")
    # set gradio progress
    tts.gr_progress = progress
    kwargs = {
        "do_sample": bool(do_sample),
        "top_p": float(top_p),
        "top_k": int(top_k) if int(top_k) > 0 else None,
        "temperature": float(temperature),
        "length_penalty": float(length_penalty),
        "num_beams": int(num_beams),
        "repetition_penalty": float(repetition_penalty),
        "max_mel_tokens": int(max_mel_tokens),
    }
    try:
        if infer_mode == "普通推理":
            output = tts.infer(prompt, text, output_path, verbose=cmd_args.verbose,
                               max_text_tokens_per_sentence=int(max_text_tokens_per_sentence),
                               **kwargs)
        else:
            # 批次推理
            output = tts.infer_fast(prompt, text, output_path, verbose=cmd_args.verbose,
                max_text_tokens_per_sentence=int(max_text_tokens_per_sentence),
                sentences_bucket_max_size=(sentences_bucket_max_size),
                **kwargs)
        return output
    except Exception as e:
        print(f"生成音频失败: {e}")
        return None

def gen_both_audio(prompt1, prompt2, text1, text2, infer_mode, max_text_tokens_per_sentence, sentences_bucket_max_size,
                  do_sample, top_p, top_k, temperature, length_penalty, num_beams, repetition_penalty, max_mel_tokens,
                  progress=gr.Progress()):
    # 生成第一个音频
    progress(0.2, desc="生成第一个音频...")
    output1 = gen_audio(
        prompt1, text1, infer_mode, max_text_tokens_per_sentence, sentences_bucket_max_size,
        do_sample, top_p, top_k, temperature, length_penalty, num_beams, repetition_penalty, max_mel_tokens,
        progress
    )
    # 生成第二个音频
    progress(0.7, desc="生成第二个音频...")
    output2 = gen_audio(
        prompt2, text2, infer_mode, max_text_tokens_per_sentence, sentences_bucket_max_size,
        do_sample, top_p, top_k, temperature, length_penalty, num_beams, repetition_penalty, max_mel_tokens,
        progress
    )
    # 检查输出并返回更新后的组件
    if output1 and output2:
        return gr.update(value=output1, visible=True), gr.update(value=output2, visible=True)
    elif output1:
        return gr.update(value=output1, visible=True), gr.update(value=None, visible=False)
    elif output2:
        return gr.update(value=None, visible=False), gr.update(value=output2, visible=True)
    else:
        return gr.update(value=None, visible=False), gr.update(value=None, visible=False)

def update_prompt_audio(prompt1, prompt2):
    # 只有当两个音频都上传后，生成按钮才可用
    if prompt1 and prompt2:
        return gr.update(interactive=True)
    return gr.update(interactive=False)

with gr.Blocks(title="IndexTTS 双音频生成器") as demo:
    mutex = threading.Lock()
    gr.HTML('''
    <h2><center>IndexTTS: 双音频生成器</h2>
    <h3><center>上传两个不同的参考音频，生成两个不同人声的结果</h3>
    ''')
    
    # 两个独立的文本输入和生成按钮
    with gr.Row():
        with gr.Column(scale=1):
            input_text1 = gr.TextArea(label="文本1", placeholder="请输入第一人声的目标文本", info="当前模型版本{}".format(tts.model_version or "1.0"), lines=3)
        with gr.Column(scale=1):
            input_text2 = gr.TextArea(label="文本2", placeholder="请输入第二人声的目标文本", info="当前模型版本{}".format(tts.model_version or "1.0"), lines=3)
        infer_mode = gr.Radio(choices=["普通推理", "批次推理"], label="推理模式", info="批次推理：更适合长句，性能翻倍", value="普通推理")
        gen_button = gr.Button("顺序生成两个语音", interactive=False)
    
    # 上栏音频生成
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 第一人声")
            prompt_audio1 = gr.Audio(label="参考音频1", sources=["upload", "microphone"], type="filepath")
            output_audio1 = gr.Audio(label="生成结果1", visible=True)
        
        # 下栏音频生成
        with gr.Column(scale=1):
            gr.Markdown("### 第二人声")
            prompt_audio2 = gr.Audio(label="参考音频2", sources=["upload", "microphone"], type="filepath")
            output_audio2 = gr.Audio(label="生成结果2", visible=True)
    
    # 高级参数设置
    with gr.Accordion("高级生成参数设置", open=False):
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("**GPT2 采样设置**")
                with gr.Row():
                    do_sample = gr.Checkbox(label="do_sample", value=True, info="是否进行采样")
                    temperature = gr.Slider(label="temperature", minimum=0.1, maximum=2.0, value=1.0, step=0.1)
                with gr.Row():
                    top_p = gr.Slider(label="top_p", minimum=0.0, maximum=1.0, value=0.8, step=0.01)
                    top_k = gr.Slider(label="top_k", minimum=0, maximum=100, value=30, step=1)
                    num_beams = gr.Slider(label="num_beams", value=3, minimum=1, maximum=10, step=1)
                with gr.Row():
                    repetition_penalty = gr.Number(label="repetition_penalty", precision=None, value=10.0, minimum=0.1, maximum=20.0, step=0.1, info="控制重复生成的惩罚力度")
                    length_penalty = gr.Number(label="length_penalty", precision=None, value=0.0, minimum=-2.0, maximum=2.0, step=0.1)
                max_mel_tokens = gr.Slider(label="max_mel_tokens", value=600, minimum=50, maximum=tts.cfg.gpt.max_mel_tokens, step=10, info="生成Token最大数量，过小导致音频被截断")
            
            with gr.Column(scale=1):
                gr.Markdown("**分句设置**")
                with gr.Row():
                    max_text_tokens_per_sentence = gr.Slider(
                        label="分句最大Token数", value=120, minimum=20, maximum=tts.cfg.gpt.max_text_tokens, step=2,
                        info="建议80~200之间，值越大，分句越长",
                    )
                    sentences_bucket_max_size = gr.Slider(
                        label="分句分桶的最大容量（批次推理生效）", value=4, minimum=1, maximum=16, step=1,
                        info="建议2-8之间，值越大，一批次推理包含的分句数越多",
                    )
    
    # 更新按钮状态
    prompt_audio1.change(
        update_prompt_audio,
        inputs=[prompt_audio1, prompt_audio2],
        outputs=[gen_button]
    )
    prompt_audio2.change(
        update_prompt_audio,
        inputs=[prompt_audio1, prompt_audio2],
        outputs=[gen_button]
    )
    
    # 生成按钮点击事件
    gen_button.click(
        gen_both_audio,
        inputs=[
            prompt_audio1, prompt_audio2, input_text1, input_text2, infer_mode,
            max_text_tokens_per_sentence, sentences_bucket_max_size,
            do_sample, top_p, top_k, temperature,
            length_penalty, num_beams, repetition_penalty, max_mel_tokens
        ],
        outputs=[output_audio1, output_audio2]
    )

demo.launch(
    server_name=cmd_args.host,
    server_port=cmd_args.port,
    share=False,
    debug=False
)


if __name__ == "__main__":
    demo.queue(20)
    demo.launch(server_name=cmd_args.host, server_port=cmd_args.port)