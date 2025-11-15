import json
from src.handlers import create_booking


class DummySlotsTable:
    def __init__(self, initial_status="AVAILABLE"):
        self.status = initial_status
        self.updated = False

    def update_item(
        self,
        Key,
        UpdateExpression,
        ConditionExpression,
        ExpressionAttributeNames,
        ExpressionAttributeValues,
        ReturnValues=None,
    ):
        if self.status != "AVAILABLE":
            from botocore.exceptions import ClientError

            raise ClientError(
                {
                    "Error": {
                        "Code": "ConditionalCheckFailedException",
                        "Message": "Slot not available",
                    }
                },
                "UpdateItem",
            )
        self.status = "BOOKED"
        self.updated = True
        return {"Attributes": {"status": self.status}}


class DummyBookingsTable:
    def __init__(self):
        self.items = []

    def put_item(self, Item):
        self.items.append(Item)


def test_create_booking_confirms_when_available(monkeypatch):
    slots_table = DummySlotsTable()
    bookings_table = DummyBookingsTable()

    monkeypatch.setattr(create_booking, "slots_table", slots_table)
    monkeypatch.setattr(create_booking, "bookings_table", bookings_table)

    event = {
        "body": json.dumps(
            {
                "slotId": "2025-11-20T1000",
                "customerName": "Peter Parker",
                "customerEmail": "peter@example.com",
                "notes": "Online",
            }
        )
    }

    result = create_booking.handler(event, None)
    assert result["statusCode"] == 201
    assert slots_table.updated is True
    assert len(bookings_table.items) == 1
