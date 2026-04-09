import boto3
from botocore.config import Config
from typing import Optional
from ..config import settings

def get_s3_client():
    if not settings.s3_access_key or not settings.s3_secret_key:
        return None
    
    s3_config = Config(
        region_name=settings.s3_region,
        signature_version='s3v4',
    )
    
    return boto3.client(
        's3',
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=s3_config
    )

def upload_file_to_s3(file_content: bytes, filename: str) -> Optional[str]:
    client = get_s3_client()
    if not client:
        return None
    
    try:
        client.put_object(
            Bucket=settings.s3_bucket,
            Key=filename,
            Body=file_content,
            ContentType='application/pdf'
        )
        # Assuming public read or generating signed URL for internal use
        if settings.s3_endpoint:
             return f"{settings.s3_endpoint}/{settings.s3_bucket}/{filename}"
        return f"https://{settings.s3_bucket}.s3.{settings.s3_region}.amazonaws.com/{filename}"
    except Exception as e:
        print(f"S3 Upload Error: {e}")
        return None

def generate_signed_url(filename: str, expires_in: int = 3600) -> Optional[str]:
    client = get_s3_client()
    if not client:
        return None
    
    try:
        url = client.generate_presigned_url(
            'get_object',
            Params={'Bucket': settings.s3_bucket, 'Key': filename},
            ExpiresIn=expires_in
        )
        return url
    except Exception as e:
        print(f"S3 Presigned URL Error: {e}")
        return None
