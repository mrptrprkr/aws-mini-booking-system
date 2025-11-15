import os
import boto3

dynamodb = boto3.resource("dynamodb")

SLOTS_TABLE_NAME = os.environ.get("SLOTS_TABLE_NAME", "Slots")
BOOKINGS_TABLE_NAME = os.environ.get("BOOKINGS_TABLE_NAME", "Bookings")

slots_table = dynamodb.Table(SLOTS_TABLE_NAME)
bookings_table = dynamodb.Table(BOOKINGS_TABLE_NAME)
