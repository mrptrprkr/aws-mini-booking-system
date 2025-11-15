import os
from common.dynamodb_client import slots_table
from common.responses import response


def handler(event, context):
    """List slots.

    If `date` queryStringParameter is provided, filter by that date and only
    return AVAILABLE slots for the public /slots endpoint.

    Both /admin/slots and /slots use this handler; behaviour is slightly
    different depending on the path.
    """
    params = (event.get("queryStringParameters") or {}) or {}
    date_filter = params.get("date")

    path = event.get("path", "")
    is_public = path.endswith("/slots") and not path.startswith("/admin")

    try:
        if date_filter:
            # Use the GSI on date
            resp = slots_table.query(
                IndexName="DateIndex",
                KeyConditionExpression="#d = :date",
                ExpressionAttributeNames={"#d": "date"},
                ExpressionAttributeValues={":date": date_filter},
            )
            items = resp.get("Items", [])
        else:
            # Fallback: scan (fine for demo; in production use better patterns)
            resp = slots_table.scan()
            items = resp.get("Items", [])

        if is_public:
            # Only show AVAILABLE slots to public endpoint
            items = [i for i in items if i.get("status") == "AVAILABLE"]

        return response(200, {"items": items})
    except Exception:
        return response(500, {"error": "Internal server error"})
