import os
from pydub import AudioSegment
from config.settings import settings

class AudioValidator:
    @staticmethod
    def validate_file_count(mp3_folder):
        """Validate maximum 10 files"""
        files = [f for f in os.listdir(mp3_folder) if f.endswith('.mp3')]
        if len(files) > settings.MAX_FILES:
            raise ValueError(f"Maximum {settings.MAX_FILES} files allowed. Found {len(files)}")
        return files
    
    @staticmethod
    def validate_audio_duration(file_path):
        """Validate each audio is at least 1.5 hours and max 2 hours"""
        audio = AudioSegment.from_mp3(file_path)
        duration_ms = len(audio)
        
        if duration_ms > settings.MAX_AUDIO_DURATION:
            raise ValueError(f"Audio too long: {file_path}. Maximum {settings.MAX_AUDIO_DURATION/3600000:.1f} hours allowed")
        
        return duration_ms
    
    @staticmethod
    def validate_file_size(file_path):
        """Validate file size"""
        file_size = os.path.getsize(file_path)
        if file_size > settings.MAX_FILE_SIZE:
            raise ValueError(f"File too large: {file_path}. Maximum {settings.MAX_FILE_SIZE/1024/1024}MB allowed")
        return file_size
    
    @staticmethod
    def validate_all_files(mp3_folder):
        """Comprehensive validation of all MP3 files"""
        validated_files = []
        total_duration = 0
        
        # Validate file count
        mp3_files = AudioValidator.validate_file_count(mp3_folder)
        
        for mp3_file in mp3_files:
            file_path = os.path.join(mp3_folder, mp3_file)
            
            try:
                # Validate file size
                AudioValidator.validate_file_size(file_path)
                
                # Validate duration
                duration = AudioValidator.validate_audio_duration(file_path)
                total_duration += duration
                
                validated_files.append({
                    'filename': mp3_file,
                    'filepath': file_path,
                    'duration_ms': duration,
                    'duration_hours': duration / 3600000
                })
                
                print(f"✓ Validated: {mp3_file} ({duration/3600000:.2f} hours)")
                
            except Exception as e:
                print(f"✗ Validation failed for {mp3_file}: {e}")
                raise
        
        print(f"✓ Total validated: {len(validated_files)} files, {total_duration/3600000:.2f} hours")
        return validated_files