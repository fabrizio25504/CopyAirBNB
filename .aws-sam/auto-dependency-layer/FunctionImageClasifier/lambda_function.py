import json
import boto3
import s3function
import bedrock_functions
from botocore.exceptions import ClientError

def lambda_handler(event, context):
    # TODO implement
    # estructura del event con S3 
    """
    {'Records': 
    [{'eventVersion': '2.1', 'eventSource': 'aws:s3', 'awsRegion': 'us-east-1', 'eventTime': '2025-09-28T02:25:51.950Z', 'eventName': 'ObjectCreated:Put', 'userIdentity': {'principalId': 'A3LBSEVGU5RBIQ'}, 'requestParameters': {'sourceIPAddress': '38.25.10.162'}, 'responseElements': {'x-amz-request-id': 'X0M1J3HAT57JJPES', 'x-amz-id-2': 'gns/DO7n1rZUE9dY4kD46SzNmvXNasEKdTlQgztcd1NJBDKyMTw53GcR1Pu1BFvaX7vu6Vc1wYw3zMdtaojbX+TuLnnBDKf1i4YHRt10Hek='}, 
        's3': {'s3SchemaVersion': '1.0', 'configurationId': 'triggerLambdaFunction', 'bucket': {'name': 'bucket-room-images-proyect', 'ownerIdentity': {'principalId': 'A3LBSEVGU5RBIQ'}, 'arn': 'arn:aws:s3:::bucket-room-images-proyect'}, 
            'object': {'key': 'X_tobeheroX.jpeg', 'size': 551522, 'eTag': '248732e515bec6f602f8fb622d0e406e', 'sequencer': '0068D89CAFD259150C'}
            }}]}
    """

    print("iniciando lambda")

    image_path = "/tmp/roomImage.jpg"
    object_name = event["Records"][0]["s3"]["object"]["key"]
    bucket_name = event["Records"][0]["s3"]["bucket"]["name"]
    s3function.download_image(bucket_name, object_name,image_path )

    bucket_output = "bucket-for-image-classifier-output"
    
    message = {
        "role": "user",
        "content": [
            {
                "text": "Imagen a analizar : "
            },
            {
                "image" : {
                    "format" : "jpeg",
                    "source": {
                        "bytes": bedrock_functions.codificarImage(image_path)
                    }
                },
            }
        ]
    }
    clientBedrock = boto3.client('bedrock-runtime',region_name = 'us-east-1')
    try:
        response = clientBedrock.converse(
                    modelId= "us.amazon.nova-pro-v1:0",
                    messages=[message],
                    system=bedrock_functions.system_prompt,
                    inferenceConfig={
                        "maxTokens": 1000,
                        "temperature": 0.2
                    }
                )
        model_response = response["output"]["message"]["content"][0]["text"]
        print(model_response)
        
        with open('/tmp/response.txt', 'w') as f:
            f.write(model_response)

        s3function.upload_file('/tmp/response.txt', bucket_output, f'description-{object_name.replace(".jpg","")}.txt')
        return {
            'statusCode': 200,
            'body': model_response
        }

    except ClientError as e:
        print(e.response['Error']['Message'])
        return {
            'statusCode': 500,
            'body': str(e)
        }

print("terminando lambda")

