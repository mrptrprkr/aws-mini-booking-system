# AWS Mini Booking System (Serverless)

A small, serverless booking backend built with **Amazon API Gateway**, **AWS Lambda (Python)** and
**Amazon DynamoDB**. It supports creating time slots, listing availability, and booking slots
without double-booking.

## Features

- REST-style API exposed via Amazon API Gateway
- Serverless business logic using AWS Lambda (Python 3.12)
- DynamoDB with conditional writes to prevent double-booking
- Clean separation of admin and public endpoints
- Infrastructure as Code using AWS SAM (Serverless Application Model)
- Basic unit tests using `pytest`
- Ready to be used by any frontend (React, Vue, static HTML or Postman)

## Architecture Overview

- API Gateway forwards HTTP requests to Lambda functions.
- Lambda functions read/write from two DynamoDB tables:
  - `Slots` – stores bookable time slots.
  - `Bookings` – stores confirmed bookings.
- Conditional updates on the `Slots` table ensure a slot can only be booked once.

## API Endpoints

All endpoints are relative to the deployed API base URL (for example, `https://xxxxxx.execute-api.region.amazonaws.com/Prod`).

### Admin Endpoints

#### `POST /admin/slots`

Create a new time slot.

Request body:

```json
{
  "date": "2025-11-20",
  "startTime": "10:00",
  "endTime": "11:00"
}
```

Response (201):

```json
{
  "message": "Slot created",
  "slot": {
    "slotId": "2025-11-20T1000",
    "date": "2025-11-20",
    "startTime": "10:00",
    "endTime": "11:00",
    "status": "AVAILABLE",
    "createdAt": "..."
  }
}
```

#### `GET /admin/slots?date=2025-11-20`

List all slots. If `date` is provided, the list is filtered by date.

### Public Endpoints

#### `GET /slots?date=2025-11-20`

List all **available** slots for the given date.

#### `POST /bookings`

Create a booking for a specific slot.

Request body:

```json
{
  "slotId": "2025-11-20T1000",
  "customerName": "Peter Parker",
  "customerEmail": "peter@example.com",
  "notes": "Online meeting preferred"
}
```

On success (201):

```json
{
  "message": "Booking confirmed",
  "booking": {
    "bookingId": "uuid",
    "slotId": "2025-11-20T1000",
    "customerName": "Peter Parker",
    "customerEmail": "peter@example.com",
    "status": "CONFIRMED",
    "createdAt": "..."
  }
}
```

If the slot has already been booked, the API returns HTTP 409 (Conflict).

#### `GET /bookings?customerEmail=peter@example.com`

List all bookings for a given customer email.

## Project Structure

```text
aws-mini-booking-system/
├─ README.md
├─ requirements.txt
├─ template.yaml                 # AWS SAM template
├─ src/
│  ├─ common/
│  │  ├─ __init__.py
│  │  ├─ dynamodb_client.py
│  │  └─ responses.py
│  └─ handlers/
│     ├─ __init__.py
│     ├─ create_slot.py
│     ├─ list_slots.py
│     ├─ create_booking.py
│     └─ list_bookings.py
├─ tests/
│  └─ unit/
│     ├─ test_create_slot.py
│     └─ test_create_booking.py
├─ .github/
│  └─ workflows/
│     └─ ci.yml
└─ .gitignore
```

## Getting Started (Local + SAM)

### Prerequisites

- Python 3.10+ (tested with 3.10/3.11/3.12)
- AWS CLI configured with appropriate credentials
- AWS SAM CLI installed

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run unit tests

```bash
pytest
```

### 3. Build and deploy with SAM

```bash
sam build
sam deploy --guided
```

During `sam deploy --guided`, SAM will ask for:
- Stack name
- AWS region
- Permissions to create IAM roles
- Whether to save the configuration for next time

After deployment, SAM will print the API endpoint URL. You can then test the API with curl or Postman.

## Example curl Requests

```bash
# Create a slot
curl -X POST "$API_BASE/admin/slots" \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2025-11-20",
    "startTime": "10:00",
    "endTime": "11:00"
  }'

# List available slots for a date
curl "$API_BASE/slots?date=2025-11-20"

# Create a booking
curl -X POST "$API_BASE/bookings" \
  -H "Content-Type: application/json" \
  -d '{
    "slotId": "2025-11-20T1000",
    "customerName": "Peter Parker",
    "customerEmail": "peter@example.com",
    "notes": "Online meeting preferred"
  }'
```

## Future Enhancements

- Authentication and authorisation with Amazon Cognito
- Booking cancellation endpoint
- Multi-tenant support (multiple service providers)
- Email notifications using Amazon SES
- Simple frontend hosted in S3 + CloudFront

## Licence

MIT – feel free to use and adapt for your own learning or portfolio.
