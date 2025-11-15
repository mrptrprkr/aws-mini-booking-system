from common.dynamodb_client import bookings_table
from common.responses import response


def handler(event, context):
    """List bookings.

    If `customerEmail` queryStringParameter is provided, use the GSI
    to fetch bookings for that email. Otherwise, scan the table.

    This is kept intentionally simple for demo purposes.
    """
    params = (event.get("queryStringParameters") or {}) or {}
    email = params.get("customerEmail")

    try:
        if email:
            resp = bookings_table.query(
                IndexName="CustomerEmailIndex",
                KeyConditionExpression="#e = :email",
                ExpressionAttributeNames={"#e": "customerEmail"},
                ExpressionAttributeValues={":email": email},
            )
            items = resp.get("Items", [])
        else:
            resp = bookings_table.scan()
            items = resp.get("Items", [])

        return response(200, {"items": items})
    except Exception:
        return response(500, {"error": "Internal server error"})
