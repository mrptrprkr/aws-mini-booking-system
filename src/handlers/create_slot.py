import json
from datetime import datetime
from common.dynamodb_client import slots_table
from common.responses import response


def handler(event, context):
    """Create a new booking slot.

    Expected JSON body:
    {
      "date": "2025-11-20",
      "startTime": "10:00",
      "endTime": "11:00"
    }
    """
    try:
        body = json.loads(event.get("body") or "{}")
        date = body["date"]
        start_time = body["startTime"]
        end_time = body["endTime"]

        # Simple deterministic slotId based on date + startTime
        normalized_time = start_time.replace(":", "")
        slot_id = f"{date}T{normalized_time}"

        item = {
            "slotId": slot_id,
            "date": date,
            "startTime": start_time,
            "endTime": end_time,
            "status": "AVAILABLE",
            "createdAt": datetime.utcnow().isoformat() + "Z",
        }

        slots_table.put_item(Item=item)

        return response(201, {"message": "Slot created", "slot": item})
    except KeyError as e:
        return response(400, {"error": f"Missing field: {str(e)}"})
    except Exception:
        # In production, log the exception to CloudWatch
        return response(500, {"error": "Internal server error"})
