import webvtt
from pydub import AudioSegment, silence
import os
import tempfile
import re
import argparse

import boto3
from dotenv import load_dotenv

load_dotenv()

AudioSegment.converter = "C:\\ffmpeg\\bin\\ffmpeg.exe"
AudioSegment.ffprobe = "C:\\ffmpeg\\bin\\ffprobe.exe"

def clean_text(text):
    """Clean and normalize text from VTT captions"""
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def create_silence(duration_ms):
    """Generate a silent audio segment of specified duration"""
    return AudioSegment.silent(duration=duration_ms)

def vtt_to_audio(vtt_file_path, output_audio_path, lang='en', voice_id='Joanna', speech_rate='medium', engine='neural', min_silence_len=100):
    """
    Convert VTT file to audio with proper timing and pauses using AWS Polly.
    """
    # Initialize AWS Polly client
    try:
        polly = boto3.client('polly', region_name=os.getenv('AWS_REGION'))
        print("Connected to AWS Polly.")
    except Exception as e:
        print(f"Could not connect to AWS Polly: {e}")
        return

    with tempfile.TemporaryDirectory() as temp_dir:
        final_audio = AudioSegment.empty()
        captions = list(webvtt.read(vtt_file_path))

        for i, caption in enumerate(captions):
            text = clean_text(caption.text)
            if not text:
                continue

            temp_mp3_path = os.path.join(temp_dir, f"segment_{i}.mp3")
            
            try:
                # Call AWS Polly for TTS
                response = polly.synthesize_speech(
                    Text=f'<speak><prosody rate="{speech_rate}">{text}</prosody></speak>',
                    TextType='ssml',
                    OutputFormat='mp3',
                    VoiceId=voice_id,
                    Engine=engine,
                    LanguageCode=lang
                )
                
                # Save the audio stream to a temporary file
                with open(temp_mp3_path, 'wb') as f:
                    f.write(response['AudioStream'].read())

            except Exception as e:
                print(f"Skipping segment {i} due to TTS error: {e}")
                continue

            audio_segment = AudioSegment.from_mp3(temp_mp3_path)

            # Calculate silence needed to align with the VTT start time
            target_start_time_ms = caption.start_in_seconds * 1000
            current_duration_ms = len(final_audio)
            
            silence_needed_ms = target_start_time_ms - current_duration_ms
            if silence_needed_ms > 0:
                final_audio += create_silence(silence_needed_ms)
            
            final_audio += audio_segment

            intended_end_time_ms = caption.end_in_seconds * 1000
            actual_end_time_ms = len(final_audio)
            if actual_end_time_ms < intended_end_time_ms:
                padding_silence = intended_end_time_ms - actual_end_time_ms
                final_audio += create_silence(padding_silence)

        if len(final_audio) > 0:
            final_audio.export(output_audio_path, format="mp3")
            print(f"Audio successfully generated and saved to: {output_audio_path}")
        else:
            print("No audio segments were generated.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert a VTT subtitle file to an audio file using MeloTTS.")
    parser.add_argument("input_vtt", help="The path to the input VTT file.")
    parser.add_argument("output_audio", help="The path to the output audio file.")
    parser.add_argument("--lang", default="en-US", help="The language for the text-to-speech conversion (e.g., 'en-US', 'ja-JP', 'cmn-CN').")
    parser.add_argument("--voice-id", default="Joanna", help="The voice ID to use for the text-to-speech conversion.")
    parser.add_argument("--speech-rate", default="medium", help="The speech rate for the text-to-speech conversion (e.g., 'x-slow', 'slow', 'medium', 'fast', 'x-fast').")
    parser.add_argument("--engine", default="neural", help="The engine to use for the text-to-speech conversion (e.g., 'standard' or 'neural').")
    
    args = parser.parse_args()
    
    vtt_to_audio(args.input_vtt, args.output_audio, lang=args.lang, voice_id=args.voice_id, speech_rate=args.speech_rate)