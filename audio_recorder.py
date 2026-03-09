import os
from subprocess import PIPE, Popen, DEVNULL

class AudioRecorder:
    def __init__(self, ffmpeg_path, mic_device, speaker_device, timestamp, output_dir="meeting_insights", sample_rate=44100):
        # Ensure the output directory exists
        os.makedirs(output_dir, exist_ok=True)

        # Use the provided timestamp for naming the file
        self.output_path = os.path.join(output_dir, f"recorded_audio_{timestamp}.wav")

        self.ffmpeg_path = ffmpeg_path
        self.mic_device = mic_device
        self.speaker_device = speaker_device
        self.sample_rate = sample_rate

    def record_audio(self):
        # Debugging: Check file path before recording
        print(f"Attempting to save audio file at: {self.output_path}")

        # Debugging: Print the audio devices being used
        print(f"Using Microphone Device: {self.mic_device}")
        print(f"Using System Audio Device: {self.speaker_device}")

        # Start FFmpeg process
        process = Popen(
            [
                self.ffmpeg_path,
                "-f", "dshow", "-i", self.mic_device,
                "-f", "dshow", "-i", self.speaker_device,
                "-filter_complex", "[0:a]volume=0.8[a1];[1:a]volume=1.0[a2];[a1][a2]amix=inputs=2:duration=longest[aout]",
                "-map", "[aout]",
                "-ac", "2", "-ar", str(self.sample_rate),
                self.output_path
            ],
            stdout=PIPE,  # Capture output for debugging
            stderr=PIPE   # Capture errors
        )

        print(f"Recording audio... Press Ctrl+C to stop. Saving to {self.output_path}")
        try:
            stdout, stderr = process.communicate()  # Wait for FFmpeg to finish
            # print("FFmpeg Output:", stdout.decode(errors="ignore"))
            # print("FFmpeg Error:", stderr.decode(errors="ignore"))
        except KeyboardInterrupt:
            print("\nStopping recording...")
            process.terminate()
            