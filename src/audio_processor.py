import os
from pydub import AudioSegment
from config.settings import settings

class AudioProcessor:
    def __init__(self):
        self.temp_chunks_folder = os.path.join(settings.TEMP_FOLDER, 'chunks')
        os.makedirs(self.temp_chunks_folder, exist_ok=True)
    
    def split_into_chunks(self, mp3_path, num_chunks=10, overlap_seconds=3):
        """Split MP3 file into equal chunks with overlap and return chunk paths
        
        Args:
            mp3_path: Path to the MP3 file
            num_chunks: Number of chunks to create (default: 10)
            overlap_seconds: Overlap duration in seconds (default: 3)
        """
        try:
            base_name = os.path.splitext(os.path.basename(mp3_path))[0]
            chunk_folder = os.path.join(self.temp_chunks_folder, base_name)
            os.makedirs(chunk_folder, exist_ok=True)
            
            # Load audio
            audio = AudioSegment.from_mp3(mp3_path)
            total_duration_ms = len(audio)
            overlap_ms = overlap_seconds * 1000
            
            # Calculate chunk length (without overlap)
            # Total audio must be covered: (num_chunks * chunk_length) - ((num_chunks-1) * overlap) = total_duration
            # Solving for chunk_length: chunk_length = (total_duration + (num_chunks-1) * overlap) / num_chunks
            chunk_length_ms = (total_duration_ms + (num_chunks - 1) * overlap_ms) // num_chunks
            
            chunk_files = []
            
            for i in range(num_chunks):
                # Calculate start time with overlap consideration
                start_time = max(0, i * chunk_length_ms - i * overlap_ms)
                end_time = min(total_duration_ms, start_time + chunk_length_ms)
                
                # For the last chunk, ensure we capture everything remaining
                if i == num_chunks - 1:
                    end_time = total_duration_ms
                
                # Extract chunk
                chunk = audio[start_time:end_time]
                
                # Export as WAV
                chunk_filename = f"{base_name}_chunk_{i:02d}.wav"
                chunk_path = os.path.join(chunk_folder, chunk_filename)
                chunk.export(chunk_path, format="wav")
                
                chunk_files.append({
                    'chunk_path': chunk_path,
                    'chunk_filename': chunk_filename,
                    'chunk_number': i,
                    'start_time_ms': start_time,
                    'end_time_ms': end_time,
                    'duration_ms': len(chunk)
                })
                
                # Calculate overlap info for logging
                if i > 0:
                    prev_end = chunk_files[i-1]['end_time_ms']
                    actual_overlap = prev_end - start_time
                    overlap_info = f" (overlap: {actual_overlap/1000:.1f}s)"
                else:
                    overlap_info = ""
                
                print(f"  ✓ Chunk {i+1}/{num_chunks}: {chunk_filename} "
                      f"({len(chunk)/1000:.1f}s, {start_time/1000:.1f}-{end_time/1000:.1f}s){overlap_info}")
            
            print(f"\n✓ Split {base_name}.mp3 into {num_chunks} chunks "
                  f"(total: {total_duration_ms/60000:.1f} min, overlap: {overlap_seconds}s)")
            
            return chunk_files
            
        except Exception as e:
            print(f"✗ Failed to split {mp3_path}: {e}")
            raise
    
    def process_all_files(self, validated_files, num_chunks=10, overlap_seconds=3):
        """Split all validated MP3 files into chunks
        
        Args:
            validated_files: List of file info dictionaries
            num_chunks: Number of chunks per file (default: 10)
            overlap_seconds: Overlap duration in seconds (default: 3)
        """
        all_chunks = {}
        
        for file_info in validated_files:
            print(f"\n📂 Processing: {file_info['filename']}")
            chunks = self.split_into_chunks(
                file_info['filepath'], 
                num_chunks=num_chunks,
                overlap_seconds=overlap_seconds
            )
            
            all_chunks[file_info['filename']] = {
                'original_file': file_info['filename'],
                'original_path': file_info['filepath'],
                'chunks': chunks,
                'total_duration': file_info['duration_ms']
            }
        
        return all_chunks
    
    def cleanup_temp_files(self):
        """Clean up temporary chunk files"""
        if settings.DELETE_TEMP_FILES and os.path.exists(self.temp_chunks_folder):
            import shutil
            shutil.rmtree(self.temp_chunks_folder)
            print("✓ Cleaned up temporary chunk files")