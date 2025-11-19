import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # AWS Configuration
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    AWS_REGION = os.getenv('AWS_REGION', 'ap-south-1')
    S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME')
    
    # Replicate API
    REPLICATE_API_TOKEN = os.getenv('REPLICATE_API_TOKEN')
    
    # Validation Limits
    MAX_FILES = int(os.getenv('MAX_FILES', 10))
    MIN_AUDIO_DURATION = int(os.getenv('MIN_AUDIO_DURATION_MINUTES', 90)) * 60 * 1000  # ms
    MAX_AUDIO_DURATION = int(os.getenv('MAX_AUDIO_DURATION_MINUTES', 120)) * 60 * 1000  # ms
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE_MB', 500)) * 1024 * 1024  # bytes
    
    # Fixed Chunk Settings (HARDCODED TO 10)
    CHUNK_COUNT = 10  # Always split into 10 chunks
    ENABLE_PARALLEL_TRANSCRIPTION = os.getenv('ENABLE_PARALLEL_TRANSCRIPTION', 'true').lower() == 'true'
    MAX_CONCURRENT_TRANSCRIPTIONS = int(os.getenv('MAX_CONCURRENT_TRANSCRIPTIONS', 5))
    
    # Paths
    INPUT_FOLDER = os.getenv('INPUT_FOLDER', './input_mp3')
    OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', './transcripts')
    TEMP_FOLDER = os.getenv('TEMP_FOLDER', './temp')
    
    # Processing Flags
    DELETE_TEMP_FILES = os.getenv('DELETE_TEMP_FILES', 'true').lower() == 'true'

settings = Settings()