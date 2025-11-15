import json
from src.handlers import create_slot


class DummyTable:
    def __init__(self):
        self.items = []

    def put_item(self, Item):
        self.items.append(Item)


def test_create_slot_happy_path(monkeypatch):
    table = DummyTable()
    monkeypatch.setattr(create_slot, "slots_table", table)

    event = {
        "body": json.dumps(
            {
                "date": "2025-11-20",
                "startTime": "10:00",
                "endTime": "11:00",
            }
        )
    }

    result = create_slot.handler(event, None)
    assert result["statusCode"] == 201
    body = json.loads(result["body"])
    assert body["slot"]["date"] == "2025-11-20"
    assert len(table.items) == 1
