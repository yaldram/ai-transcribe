import os
import json
from datetime import datetime
from config.settings import settings

from src.validation import AudioValidator
from src.audio_processor import AudioProcessor
from src.s3_manager import S3Manager
from src.transcription_service import TranscriptionService


class AudioTranscriber:
    def __init__(self):
        self.validator = AudioValidator()
        self.audio_processor = AudioProcessor()
        self.s3_manager = S3Manager()
        self.transcription_service = TranscriptionService()
        
        # Ensure output directory exists
        os.makedirs(settings.OUTPUT_FOLDER, exist_ok=True)
    
    def run_pipeline(self):
        """Main pipeline execution with fixed 10-chunk processing"""
        print("🎧 Starting Audio Transcription Pipeline")
        print("=" * 60)
        print(f"📁 Input folder: {settings.INPUT_FOLDER}")
        print(f"✂️  Chunk strategy: Fixed 10 chunks per MP3")
        print(f"⚡ Parallel processing: {settings.ENABLE_PARALLEL_TRANSCRIPTION}")
        print("=" * 60)
        
        try:
            # Step 1: Validation
            print("\n📋 Step 1: Validating MP3 files...")
            validated_files = self.validator.validate_all_files(settings.INPUT_FOLDER)
            
            if not validated_files:
                print("❌ No valid MP3 files found.")
                return
            
            # Step 2: Split into 10 chunks each
            print("\n✂️  Step 2: Splitting MP3 files into 10 chunks each...")
            all_chunks = self.audio_processor.process_all_files(validated_files, 20)
            
            # Step 3: Upload chunks to S3
            print("\n☁️  Step 3: Uploading chunks to S3...")
            all_s3_urls = self.s3_manager.upload_all_chunks(all_chunks)
            
            # Step 4: Parallel transcription
            print("\n🎤 Step 4: Transcribing chunks in parallel...")
            all_transcripts = self.transcription_service.transcribe_all_files(all_s3_urls)
            
            # # Step 5: Save results
            print("\n💾 Step 5: Saving transcripts...")
            self.save_transcripts(all_transcripts)
            
            # Step 6: Cleanup
            print("\n🧹 Step 6: Cleaning up...")
            self.audio_processor.cleanup_temp_files()
            
            # # Final summary
            self.print_summary(all_transcripts)
            
            print("\n✅ Pipeline completed successfully!")
            
        except Exception as e:
            print(f"\n❌ Pipeline failed: {e}")
            raise
    
    def save_transcripts(self, all_transcripts):
        """Save transcripts to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save individual transcripts
        for original_file, transcript_info in all_transcripts.items():
            base_name = os.path.splitext(original_file)[0]
            output_file = os.path.join(
                settings.OUTPUT_FOLDER, 
                f"{base_name}_transcript_{timestamp}.txt"
            )
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(transcript_info['final_transcript'])
            print(f"✓ Saved: {output_file}")
        
        # Save detailed report
        summary_file = os.path.join(
            settings.OUTPUT_FOLDER, 
            f"transcription_summary_{timestamp}.json"
        )
        
        summary = {
            'timestamp': timestamp,
            'total_files': len(all_transcripts),
            'chunk_strategy': 'fixed_10_chunks_per_file',
            'parallel_processing': settings.ENABLE_PARALLEL_TRANSCRIPTION,
            'files': []
        }
        
        for original_file, transcript_info in all_transcripts.items():
            file_summary = {
                'original_file': original_file,
                'successful_chunks': transcript_info['successful_chunks'],
                'total_chunks': 10,  # Always 10
                'success_rate': f"{(transcript_info['successful_chunks']/10)*100:.1f}%"
            }
            summary['files'].append(file_summary)
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        print(f"✓ Summary: {summary_file}")
    
    def print_summary(self, all_transcripts):
        """Print final summary to console"""
        print("\n" + "=" * 60)
        print("📊 TRANSCRIPTION SUMMARY")
        print("=" * 60)
        
        total_successful = 0
        total_chunks = len(all_transcripts) * 10  # Always 10 chunks per file
        
        for original_file, transcript_info in all_transcripts.items():
            successful = transcript_info['successful_chunks']
            total_successful += successful
            
            print(f"📄 {original_file}: {successful}/10 chunks ({successful/10*100:.1f}%)")
        
        print("=" * 60)
        print(f"🎯 OVERALL: {total_successful}/{total_chunks} chunks ({total_successful/total_chunks*100:.1f}%)")
        print(f"📁 Files processed: {len(all_transcripts)}")

def main():
    """Main entry point"""
    # Check if input folder exists
    if not os.path.exists(settings.INPUT_FOLDER):
        print(f"❌ Input folder not found: {settings.INPUT_FOLDER}")
        print("Please create the folder and add MP3 files, or update INPUT_FOLDER in .env")
        return
    
    # Check if folder has MP3 files
    mp3_files = [f for f in os.listdir(settings.INPUT_FOLDER) if f.endswith('.mp3')]
    if not mp3_files:
        print(f"❌ No MP3 files found in: {settings.INPUT_FOLDER}")
        return
    
    # Run pipeline
    transcriber = AudioTranscriber()
    transcriber.run_pipeline()

if __name__ == "__main__":
    main()