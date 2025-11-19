# Audio Transcription Pipeline

A Python-based audio transcription system that processes MP3 files using IBM Granite speech models via Replicate. The pipeline automatically converts MP3 files to WAV format, splits them into chunks, uploads to S3, and transcribes them in parallel.

## Overview

This project provides an automated pipeline for transcribing long-form audio files (90-120 minutes) by:
1. Validating MP3 files
2. Converting MP3 to WAV format
3. Splitting audio into 10 equal chunks with overlap
4. Uploading chunks to AWS S3
5. Transcribing chunks in parallel using IBM Granite models via Replicate
6. Combining transcripts and saving results

## Architecture & Workflow

### High-Level Flow

```
MP3 Files → Validation → MP3→WAV Conversion → Chunking (10 chunks) → S3 Upload → Parallel Transcription → Transcript Assembly → Output
```

### Detailed Pipeline Steps

#### Step 1: Validation 📋
- Validates file count (max 10 files)
- Checks file size (max 500MB per file)
- Verifies audio duration (90-120 minutes per file)
- Ensures all files are valid MP3 format

#### Step 2: Audio Processing ✂️
- **MP3 to WAV Conversion**: Each MP3 file is converted to WAV format using `pydub`
- **Chunking Strategy**: Each file is split into exactly **10 equal chunks** with:
  - **3-second overlap** between consecutive chunks (to prevent word cutting)
  - Automatic duration calculation to ensure full coverage
  - Chunks exported as WAV files in temporary directory

#### Step 3: S3 Upload ☁️
- Each WAV chunk is uploaded to AWS S3 bucket
- Files are organized by original filename: `chunks/{filename}/{chunk_filename}.wav`
- Public URLs are generated for Replicate API access
- All chunks for a file are uploaded sequentially

#### Step 4: Parallel Transcription 🎤
- Uses **IBM Granite Speech 3.3 8B** model via Replicate API
- **Parallel Processing**: Multiple chunks transcribed simultaneously (configurable, default: 5 concurrent)
- Each chunk transcription includes:
  - System prompt for verbatim transcription
  - Context prompt for academic discussions
  - Temperature: 0.0 (deterministic)
  - Max tokens: 4096

#### Step 5: Transcript Assembly 💾
- Chunks are sorted by chunk number
- Transcripts are combined with timestamps
- Final output includes:
  - Individual transcript files (`.txt`)
  - Summary JSON report with success rates

#### Step 6: Cleanup 🧹
- Temporary chunk files are deleted (if enabled)
- S3 files remain for potential reuse

## Prerequisites

- Python 3.9+
- Poetry (for dependency management)
- FFmpeg (required by pydub for audio processing)
- AWS Account with S3 bucket
- Replicate API account with API token

### Installing FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [FFmpeg website](https://ffmpeg.org/download.html) and add to PATH

## Installation

1. **Clone the repository** (if applicable) or navigate to the project directory

2. **Install dependencies using Poetry:**
```bash
poetry install
```

3. **Activate the Poetry environment:**
```bash
poetry shell
```

## Configuration

Create a `.env` file in the project root with the following variables:

```env
# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=ap-south-1
S3_BUCKET_NAME=your-bucket-name

# Replicate API
REPLICATE_API_TOKEN=your_replicate_api_token

# Validation Limits (optional - defaults shown)
MAX_FILES=10
MIN_AUDIO_DURATION_MINUTES=90
MAX_AUDIO_DURATION_MINUTES=120
MAX_FILE_SIZE_MB=500

# Processing Configuration (optional - defaults shown)
ENABLE_PARALLEL_TRANSCRIPTION=true
MAX_CONCURRENT_TRANSCRIPTIONS=5
DELETE_TEMP_FILES=true

# Paths (optional - defaults shown)
INPUT_FOLDER=./input_mp3
OUTPUT_FOLDER=./transcripts
TEMP_FOLDER=./temp
```

### Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `MAX_FILES` | 10 | Maximum number of MP3 files to process |
| `MIN_AUDIO_DURATION_MINUTES` | 90 | Minimum audio duration in minutes |
| `MAX_AUDIO_DURATION_MINUTES` | 120 | Maximum audio duration in minutes |
| `MAX_FILE_SIZE_MB` | 500 | Maximum file size in MB |
| `ENABLE_PARALLEL_TRANSCRIPTION` | true | Enable parallel chunk transcription |
| `MAX_CONCURRENT_TRANSCRIPTIONS` | 5 | Number of concurrent transcription jobs |
| `DELETE_TEMP_FILES` | true | Delete temporary chunk files after processing |
| `INPUT_FOLDER` | ./input_mp3 | Folder containing input MP3 files |
| `OUTPUT_FOLDER` | ./transcripts | Folder for output transcript files |
| `TEMP_FOLDER` | ./temp | Folder for temporary chunk files |

## Usage

### Basic Usage

1. **Place MP3 files** in the `input_mp3` folder (or folder specified in `INPUT_FOLDER`)

2. **Run the transcription pipeline:**
```bash
poetry run transcribe
```

Or if you're in the Poetry shell:
```bash
python -m src.main
```

### Expected Input

- **Format**: MP3 files (`.mp3` extension)
- **Duration**: 90-120 minutes per file
- **File Size**: Maximum 500MB per file
- **Quantity**: Maximum 10 files per run

### Output Structure

The pipeline generates:

1. **Individual Transcript Files**: `{filename}_transcript_{timestamp}.txt`
   - Contains full transcript with chunk timestamps
   - Format: `[Chunk X/10 - MM:SS]` followed by transcript text

2. **Summary JSON**: `transcription_summary_{timestamp}.json`
   - Contains metadata about the transcription run
   - Includes success rates per file
   - Lists all processed files and chunk statistics

### Example Output

**Transcript File:**
```
TRANSCRIPT FOR: lecture_001.mp3
==================================================

[Chunk 1/10 - 00:00]
This is the beginning of the lecture...

[Chunk 2/10 - 09:57]
Continuing with the discussion...

==================================================
SUMMARY: 10/10 chunks transcribed successfully
```

**Summary JSON:**
```json
{
  "timestamp": "20240101_120000",
  "total_files": 2,
  "chunk_strategy": "fixed_10_chunks_per_file",
  "parallel_processing": true,
  "files": [
    {
      "original_file": "lecture_001.mp3",
      "successful_chunks": 10,
      "total_chunks": 10,
      "success_rate": "100.0%"
    }
  ]
}
```

## Project Structure

```
audio-transcribe/
├── src/
│   ├── __init__.py
│   ├── main.py                 # Main entry point and pipeline orchestration
│   ├── validation.py           # MP3 file validation logic
│   ├── audio_processor.py      # MP3→WAV conversion and chunking
│   ├── s3_manager.py           # S3 upload functionality
│   └── transcription_service.py # Replicate API integration and parallel transcription
├── config/
│   ├── __init__.py
│   └── settings.py             # Configuration management
├── input_mp3/                  # Input MP3 files (create if needed)
├── transcripts/                # Output transcript files
├── temp/                       # Temporary chunk files (auto-created)
├── pyproject.toml              # Poetry dependencies
├── poetry.lock                 # Locked dependency versions
└── README.md                   # This file
```

## Technical Details

### Audio Processing

- **Library**: `pydub` with FFmpeg backend
- **Chunking Algorithm**: 
  - Divides total duration into 10 equal segments
  - Applies 3-second overlap between chunks
  - Formula: `chunk_length = (total_duration + (num_chunks-1) * overlap) / num_chunks`
- **Output Format**: WAV (uncompressed, required by Replicate API)

### Transcription Model

- **Model**: `ibm-granite/granite-speech-3.3-8b`
- **Platform**: Replicate API
- **Parameters**:
  - Temperature: 0.0 (deterministic output)
  - Max tokens: 4096
  - Top-k: 1
  - Top-p: 1.0
- **Prompt Strategy**: System prompt enforces verbatim transcription without summarization

### Parallel Processing

- Uses Python's `concurrent.futures.ThreadPoolExecutor`
- Default: 5 concurrent transcriptions
- Chunks are processed in parallel but results are sorted by chunk number
- Failed chunks are marked but don't stop the pipeline

### S3 Storage

- Files are organized by original filename
- Public read access required for Replicate API
- Files remain in S3 after transcription (for potential reuse)

## Error Handling

The pipeline includes comprehensive error handling:

- **Validation Errors**: Stops pipeline if files don't meet requirements
- **Processing Errors**: Logs errors but continues with remaining files
- **Transcription Errors**: Marks failed chunks but continues processing
- **S3 Errors**: Raises exceptions for upload failures

Failed chunks are marked in the output with error messages.

## Performance Considerations

- **Chunking**: 10 chunks per file balances processing time and API costs
- **Parallel Processing**: Configurable concurrency to balance speed and API rate limits
- **Overlap**: 3-second overlap prevents word cutting at chunk boundaries
- **Temporary Files**: Automatically cleaned up after successful processing

## Troubleshooting

### Common Issues

1. **FFmpeg not found**
   - Ensure FFmpeg is installed and in PATH
   - Verify with: `ffmpeg -version`

2. **S3 upload failures**
   - Check AWS credentials in `.env`
   - Verify S3 bucket exists and is accessible
   - Ensure bucket has public read permissions

3. **Replicate API errors**
   - Verify API token is valid
   - Check API rate limits
   - Ensure S3 URLs are publicly accessible

4. **Audio processing errors**
   - Verify MP3 files are not corrupted
   - Check file format compatibility
   - Ensure sufficient disk space for temporary files

## Dependencies

- `replicate` (^1.0.7) - Replicate API client
- `pydub` (^0.25.1) - Audio processing
- `boto3` (^1.40.55) - AWS S3 integration
- `python-dotenv` (^1.1.1) - Environment variable management
- `ffmpeg-python` (^0.2.0) - FFmpeg Python bindings
- `requests` (^2.31.0) - HTTP requests

## License

[Add your license information here]

## Author

Arsalan Yaldram

## Contributing

[Add contribution guidelines if applicable]

