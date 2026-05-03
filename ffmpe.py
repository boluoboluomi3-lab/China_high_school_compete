import shutil
import subprocess
from pathlib import Path

# ==============================================
# 【1】FFmpeg 自动查找（完全适配你的文件夹结构）
# ==============================================
def get_ffmpeg_path():
    # 自动获取项目根目录
    PROJECT_ROOT = Path(__file__).parent.absolute()

    # 适配你的结构：ffmpeg_bin/bin/ffmpeg.exe
    ffmpeg_in_project = PROJECT_ROOT / "ffmpeg_bin" / "bin" / "ffmpeg.exe"

    # 1. 优先用项目里的 ffmpeg
    if ffmpeg_in_project.exists():
        return str(ffmpeg_in_project)

    # 2. 系统 PATH 查找
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg

    # 3. 兜底常见路径
    for path in [
        "C:/ffmpeg/bin/ffmpeg.exe",
        "D:/ffmpeg/bin/ffmpeg.exe",
        str(PROJECT_ROOT / "ffmpeg/bin/ffmpeg.exe")
    ]:
        if Path(path).exists():
            return path

    return None

# ==============================================
# 【2】从视频提取音频（你原来的函数 + 自动ffmpeg）
# ==============================================
def extract_audio(video_path, max_seconds=180):
    ffmpeg = get_ffmpeg_path() # 修改后的代码
    if not ffmpeg:
        return None, "请安装 ffmpeg 并放入 ffmpeg_bin/bin 目录下"

    audio_output = Path(video_path).stem + "_audio.wav"

    try:
        subprocess.run([
            ffmpeg,
            "-i", video_path,
            "-t", str(max_seconds),
            "-ac", 1,
            "-ar", 16000,
            "-y", audio_output
        ], check=True, capture_output=True)
        return str(audio_output), "音频提取成功"
    except Exception as e:
        return None, f"提取失败：{str(e)}"

# ==============================================
# 【3】 faster-whisper 语音识别（整合完成）
# ==============================================
from faster_whisper import WhisperModel

def speech_to_text(audio_path, device="auto"):
    try:
        # 低显存 / CPU 友好模式
        model = WhisperModel("base", device="cpu", compute_type="int8")

        segments, info = model.transcribe(audio_path, language="zh")
        text = "".join([seg.text for seg in segments])
        return text.strip(), "识别完成"
    except Exception as e:
        return None, f"语音识别失败：{str(e)}"

# ==============================================
# 【4】一键：视频 → 音频 → 文字（你APP直接调用）
# ==============================================
def video_to_text(video_path):
    # 1. 提取音频
    audio_path, msg = extract_audio(video_path)
    if not audio_path:
        return None, msg

    # 2. 语音识别
    text, msg = speech_to_text(audio_path)
    if not text:
        return None, msg

    return text, "视频分析完成：已提取语音内容"

# ==============================================
# 测试运行
# ==============================================
if __name__ == "__main__":
    print("ffmpeg 路径是否正确：", get_ffmpeg_path())