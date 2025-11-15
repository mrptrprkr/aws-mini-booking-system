import json

def response(status_code: int, body: dict):
    """Standard JSON HTTP response for API Gateway Lambda Proxy."""
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body),
    }
