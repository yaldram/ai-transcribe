import replicate
import os
import concurrent.futures
from config.settings import settings

class TranscriptionService:
    def __init__(self):
        os.environ["REPLICATE_API_TOKEN"] = settings.REPLICATE_API_TOKEN
    
    def transcribe_single_chunk(self, chunk_url, chunk_info):
        """Transcribe single audio chunk using Replicate"""
        try:
            print(f"  🎤 Transcribing chunk {chunk_info['chunk_number']+1}/10: {chunk_info['chunk_filename']}")
            
            output = replicate.run(
                "ibm-granite/granite-speech-3.3-8b",
                input= {
                    "audio": [chunk_url],
                    "max_tokens": 4096,
                    "temperature": 0.0,
                    "top_k": 1,
                    "top_p": 1.0,
                    "system_prompt": "You are a transcription engine. Your only task is to convert speech to text verbatim, without summarizing, paraphrasing, explaining or adding anything from your side. Transcribe the following audio file exactly as spoken.",
                    "prompt": "Context: Academic discussion on mysticism and Shi'i Islam.\n\nTranscribe:."
                }
            )
            
            transcribed_text = ''.join(output)
            print(f"  ✓ Completed chunk {chunk_info['chunk_number']+1}/10")
            
            return {
                'chunk_number': chunk_info['chunk_number'],
                'chunk_filename': chunk_info['chunk_filename'],
                'transcript': transcribed_text,
                'start_time_ms': chunk_info['start_time_ms'],
                'end_time_ms': chunk_info['end_time_ms'],
                'success': True
            }
            
        except Exception as e:
            print(f"  ✗ Transcription failed for chunk {chunk_info['chunk_number']+1}/10: {e}")
            return {
                'chunk_number': chunk_info['chunk_number'],
                'chunk_filename': chunk_info['chunk_filename'],
                'transcript': f"TRANSCRIPTION FAILED: {str(e)}",
                'start_time_ms': chunk_info['start_time_ms'],
                'end_time_ms': chunk_info['end_time_ms'],
                'success': False,
                'error': str(e)
            }
    
    def transcribe_chunks_parallel(self, chunk_urls):
        """Transcribe multiple chunks in parallel using ThreadPoolExecutor"""
        transcripts = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=settings.MAX_CONCURRENT_TRANSCRIPTIONS) as executor:
            # Submit all transcription tasks
            future_to_chunk = {
                executor.submit(self.transcribe_single_chunk, chunk_url['s3_url'], chunk_url): chunk_url
                for chunk_url in chunk_urls
            }
            
            # Collect results as they complete
            for future in concurrent.futures.as_completed(future_to_chunk):
                chunk_info = future_to_chunk[future]
                try:
                    result = future.result()
                    transcripts.append(result)
                except Exception as e:
                    print(f"✗ Unexpected error in transcription: {e}")
                    transcripts.append({
                        'chunk_number': chunk_info['chunk_number'],
                        'chunk_filename': chunk_info['chunk_filename'],
                        'transcript': f"UNEXPECTED ERROR: {str(e)}",
                        'success': False,
                        'error': str(e)
                    })
        
        # Sort transcripts by chunk number for proper ordering
        transcripts.sort(key=lambda x: x['chunk_number'])
        return transcripts
    
    def combine_transcripts(self, chunk_transcripts, original_filename):
        """Combine chunk transcripts into final transcript with timestamps"""
        combined_text = f"TRANSCRIPT FOR: {original_filename}\n"
        combined_text += "=" * 50 + "\n\n"
        
        successful_chunks = 0
        total_chunks = len(chunk_transcripts)
        
        for chunk in chunk_transcripts:
            start_min = chunk['start_time_ms'] // 60000
            start_sec = (chunk['start_time_ms'] % 60000) // 1000
            
            combined_text += f"[Chunk {chunk['chunk_number']+1}/10 - {start_min:02d}:{start_sec:02d}]\n"
            
            if chunk['success']:
                combined_text += chunk['transcript'] + "\n\n"
                successful_chunks += 1
            else:
                combined_text += f"*** TRANSCRIPTION FAILED: {chunk.get('error', 'Unknown error')} ***\n\n"
        
        # Add summary
        combined_text += "\n" + "=" * 50 + "\n"
        combined_text += f"SUMMARY: {successful_chunks}/10 chunks transcribed successfully\n"
        
        return combined_text
    
    def transcribe_all_files(self, all_s3_urls):
        """Transcribe all files by processing their chunks in parallel"""
        all_transcripts = {}
        
        for original_file, chunk_urls in all_s3_urls.items():
            print(f"\n🎧 Transcribing: {original_file}")
            print(f"   Processing 10 chunks in parallel...")
            
            # Transcribe all chunks for this file
            chunk_transcripts = self.transcribe_chunks_parallel(chunk_urls)
            
            # Combine chunks into final transcript
            final_transcript = self.combine_transcripts(chunk_transcripts, original_file)
            
            all_transcripts[original_file] = {
                'original_file': original_file,
                'chunk_transcripts': chunk_transcripts,
                'final_transcript': final_transcript,
                'successful_chunks': len([ct for ct in chunk_transcripts if ct['success']]),
                'total_chunks': len(chunk_transcripts)  # This will always be 10
            }
            
            print(f"✓ Completed: {original_file} ({all_transcripts[original_file]['successful_chunks']}/10 chunks successful)")
        
        return all_transcripts