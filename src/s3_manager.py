import boto3
import os
from botocore.exceptions import ClientError
from config.settings import settings

class S3Manager:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.S3_BUCKET_NAME
    
    def upload_chunk(self, local_path, s3_key):
        """Upload single chunk to S3 bucket with public read access"""
        try:
            self.s3_client.upload_file(
                local_path,
                self.bucket_name,
                s3_key,
            )
            
            # Generate public URL
            url = f"https://{self.bucket_name}.s3.{settings.AWS_REGION}.amazonaws.com/{s3_key}"
            return url
            
        except ClientError as e:
            print(f"✗ S3 upload failed for {local_path}: {e}")
            raise
    
    def upload_chunks_for_file(self, file_chunks):
        """Upload all chunks for a single MP3 file"""
        s3_urls = []
        original_file = file_chunks['original_file']
        base_name = os.path.splitext(original_file)[0]
        
        print(f"☁️  Uploading chunks for: {original_file}")
        
        for chunk_info in file_chunks['chunks']:
            s3_key = f"chunks/{base_name}/{chunk_info['chunk_filename']}"
            public_url = self.upload_chunk(chunk_info['chunk_path'], s3_key)
            
            s3_urls.append({
                'original_file': original_file,
                'chunk_filename': chunk_info['chunk_filename'],
                'chunk_number': chunk_info['chunk_number'],
                's3_url': public_url,
                's3_key': s3_key,
                'start_time_ms': chunk_info['start_time_ms'],
                'end_time_ms': chunk_info['end_time_ms']
            })
            
            print(f"  ✓ Uploaded chunk {chunk_info['chunk_number']+1}: {chunk_info['chunk_filename']}")
        
        print(f"✓ All chunks uploaded for: {original_file}")
        return s3_urls
    
    def upload_all_chunks(self, all_chunks):
        """Upload chunks for all MP3 files"""
        all_s3_urls = {}
        
        for original_file, file_chunks in all_chunks.items():
            s3_urls = self.upload_chunks_for_file(file_chunks)
            all_s3_urls[original_file] = s3_urls
        
        return all_s3_urls