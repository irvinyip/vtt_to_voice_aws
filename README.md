# VTT to Voice (AWS)

This project provides a Python script to convert WebVTT (.vtt) subtitle files into audio files using Amazon Web Services (AWS) Polly for text-to-speech (TTS) synthesis. The script ensures that the timing and pauses of the original subtitles are accurately reflected in the generated audio.

## Features

- **VTT to Audio Conversion**: Converts subtitle text from a VTT file into a single audio file.
- **Accurate Timing**: Maintains the original timing of the subtitles by inserting silence between audio segments.
- **AWS Polly Integration**: Utilizes AWS Polly for high-quality, natural-sounding speech synthesis.
- **Customizable Voice and Language**: Supports various languages, voices, and speech rates available through AWS Polly.
- **Temporary File Management**: Uses a temporary directory to store intermediate audio segments, which is automatically cleaned up.

## Prerequisites

Before you begin, ensure you have the following installed and configured:

- **Python 3.x**
- **FFmpeg**: The script requires FFmpeg for audio processing. Make sure it's installed and accessible in your system's PATH.
- **AWS Account**: You need an AWS account with access to the Polly service.
- **AWS Credentials**: Configure your AWS credentials (access key and secret key) and region. The script uses `boto3` and will look for credentials in the standard locations (e.g., `~/.aws/credentials`) or environment variables.

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/vtt-to-voice-aws.git
   cd vtt-to-voice-aws
   ```

2. **Install the required Python packages**:
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: You may need to create a `requirements.txt` file with the necessary dependencies: `webvtt-py`, `pydub`, `boto3`, `python-dotenv`)*

3. **Set up your environment variables**:
   Create a `.env` file in the project root and add your AWS region and access key:
   ```
   AWS_ACCESS_KEY_ID=your_key
   AWS_SECRET_ACCESS_KEY=your_access_key
   AWS_REGION=ap-northeast-1
   ```
   Prefer ap-northeast-1 (Japan) since HK AWS ap-east-1 cannot generate some languages.

## Usage

You can run the script from the command line with the following arguments:

```bash
python main_aws.py <input_vtt> <output_audio> [--lang <language>] [--voice-id <voice_id>] [--speech-rate <rate>] [--engine <engine>]
```

### Arguments

- `input_vtt`: The path to the input VTT subtitle file.
- `output_audio`: The path where the output audio file will be saved.
- `--lang` (optional): The language for the TTS conversion (e.g., `en-US`, `ja-JP`, `cmn-CN`). Default is `en-US`.
- `--voice-id` (optional): The voice ID to use for the TTS conversion (e.g., `Joanna`, `Mizuki`, `Zhiyu`). Default is `Joanna`.
- `--speech-rate` (optional): The speech rate (e.g., `x-slow`, `slow`, `medium`, `fast`, `x-fast`). Default is `medium`.
- `--engine` (optional): The TTS engine (`standard` or `neural`). Default is `neural`.

### Example

To convert a Japanese subtitle file (`subtitle-ja.vtt`) into an audio file (`output-jp.mp3`) using the `Mizuki` voice:

```bash
python main_aws.py subtitle-ja.vtt output-jp.mp3 --lang ja-JP --voice-id Mizuki --speech-rate fast --engine neural
```

## How It Works

1. **Parse VTT**: The script reads the VTT file and extracts the captions, including their start and end times.
2. **Clean Text**: Each caption's text is cleaned to remove any HTML-like tags.
3. **Synthesize Speech**: For each caption, the script calls the AWS Polly API to synthesize the text into an MP3 audio segment.
4. **Align Audio**: The script calculates the necessary silence to insert before each audio segment to match the VTT's timing.
5. **Concatenate and Export**: All audio segments and silences are concatenated into a single audio file, which is then exported in MP3 format.

## Supported Languages and Voices

https://docs.aws.amazon.com/polly/latest/dg/available-voices.html

- **Languages (lang)**: `en-US`, `ja-JP`, `cmn-CN`, `yue-CN`, `ko-KR`
- **Voices (voice-id)**: `Joanna`, `Mizuki`, `Zhiyu`, `Hiujin`, `Seoyeon`

**No Thai / Vietnamese at this moment**

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.