import boto3
from botocore.exceptions import ClientError

def download_image(bucket_name, object_name, file_name):
    s3 = boto3.client('s3')
    try:
        s3.download_file(bucket_name, object_name, file_name)
    except ClientError as e:
        print(f"Error downloading file: {e}")
        
def upload_file(file_name, bucket_name, object_name):
    s3 = boto3.client('s3')
    try:
        response = s3.upload_file(file_name, bucket_name, object_name)
        return True
    except ClientError as e:
        print(f"Error uploading file: {e}")
        return False
