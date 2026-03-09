import os
from dotenv import load_dotenv
from imageio_ffmpeg import get_ffmpeg_exe
from vosk import Model

load_dotenv()

SAMPLE_RATE = 16000
ffmpeg_path = get_ffmpeg_exe()
system_audio_device = "audio=Stereo Mix (Realtek(R) Audio)"
microphone_device = "audio=Microphone Array (Realtek(R) Audio)"
# system_audio_device = "audio=Headset Earphone (EPOS IMPACT 60)"
# microphone_device = "audio=Headset Microphone (EPOS IMPACT 60)"
model = Model(lang="en-us")
