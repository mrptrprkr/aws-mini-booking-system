import json
import uuid
from datetime import datetime

from botocore.exceptions import ClientError
from common.dynamodb_client import slots_table, bookings_table
from common.responses import response


def handler(event, context):
    """Create a booking for a given slot.

    Expected JSON body:
    {
      "slotId": "2025-11-20T1000",
      "customerName": "Peter Parker",
      "customerEmail": "peter@example.com",
      "notes": "Online meeting preferred"
    }
    """
    try:
        body = json.loads(event.get("body") or "{}")

        slot_id = body["slotId"]
        customer_name = body["customerName"]
        customer_email = body["customerEmail"]
        notes = body.get("notes", "")

        # 1. Atomically change the slot from AVAILABLE -> BOOKED
        try:
            slots_table.update_item(
                Key={"slotId": slot_id},
                UpdateExpression="SET #s = :booked",
                ConditionExpression="#s = :available",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={
                    ":available": "AVAILABLE",
                    ":booked": "BOOKED",
                },
                ReturnValues="ALL_NEW",
            )
        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                # Slot was not AVAILABLE (already booked or does not exist)
                return response(
                    409,
                    {
                        "error": "Slot is no longer available",
                        "slotId": slot_id,
                    },
                )
            else:
                return response(500, {"error": "Error updating slot"})

        # 2. If we got here, the slot is BOOKED – create booking record
        booking_id = str(uuid.uuid4())

        booking_item = {
            "bookingId": booking_id,
            "slotId": slot_id,
            "customerName": customer_name,
            "customerEmail": customer_email,
            "notes": notes,
            "status": "CONFIRMED",
            "createdAt": datetime.utcnow().isoformat() + "Z",
        }

        bookings_table.put_item(Item=booking_item)

        return response(
            201,
            {
                "message": "Booking confirmed",
                "booking": booking_item,
            },
        )

    except KeyError as e:
        return response(400, {"error": f"Missing field: {str(e)}"})
    except Exception:
        return response(500, {"error": "Internal server error"})
