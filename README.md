# Bitespeed Backend Task – Identity Reconciliation

## Overview

This project implements the **Identity Reconciliation API** for the Bitespeed backend task.

The goal is to identify and link multiple contact records that belong to the **same customer**, even if the customer uses **different email addresses or phone numbers** during different purchases.

The system consolidates these records into a **single primary contact** with associated **secondary contacts**.

---

## Problem Statement

Customers may place orders using different combinations of:

* Email
* Phone Number

Example:

Order 1

```
email = lorraine@hillvalley.edu
phoneNumber = 123456
```

Order 2

```
email = mcfly@hillvalley.edu
phoneNumber = 123456
```

Since the **phone number is the same**, both orders belong to the **same customer**.

The backend must detect this and **link both contacts together**.

---

## Solution Approach

The `/identify` API works as follows:

1. **Search existing contacts**

   * Find contacts where email OR phoneNumber matches the incoming request.

2. **No existing contact**

   * Create a new contact with:
   * `linkPrecedence = primary`

3. **Existing contacts found**

   * Determine the **primary contact** (oldest record).

4. **Merge multiple primaries**

   * If multiple primary contacts are found, the **oldest remains primary**
   * The others are converted to **secondary contacts**.

5. **Create secondary contact**

   * If the incoming request contains **new information** not already stored.

6. **Return consolidated contact information**

---

## API Endpoint

### POST `/identify`

Request Body

```json
{
 "email": "string",
 "phoneNumber": "string"
}
```

Both fields are optional but **at least one must be provided**.

---

## Example Request

```json
{
 "email": "mcfly@hillvalley.edu",
 "phoneNumber": "123456"
}
```

---

## Example Response

```json
{
 "contact": {
   "primaryContactId": 1,
   "emails": [
     "lorraine@hillvalley.edu",
     "mcfly@hillvalley.edu"
   ],
   "phoneNumbers": [
     "123456"
   ],
   "secondaryContactIds": [
     23
   ]
 }
}
```

---

## Database Schema

Table: **Contact**

| Field          | Type     | Description           |
| -------------- | -------- | --------------------- |
| id             | Integer  | Unique contact ID     |
| email          | String   | Customer email        |
| phoneNumber    | String   | Customer phone number |
| linkedId       | Integer  | ID of primary contact |
| linkPrecedence | String   | primary or secondary  |
| createdAt      | DateTime | Record creation time  |
| updatedAt      | DateTime | Last update time      |
| deletedAt      | DateTime | Soft delete field     |

---

## Tech Stack

* **Backend Framework:** FastAPI
* **Language:** Python
* **Database:** SQLite
* **ORM:** SQLAlchemy

---

## How to Run the Project

### 1 Install dependencies

```
pip install -r requirements.txt
```

### 2 Run the server

```
uvicorn main:app --reload
```

Server will start at:

```
http://127.0.0.1:8000
```

Swagger documentation:

```
http://127.0.0.1:8000/docs
```

---

## API Testing

You can test the API using:

* Swagger UI
* Postman
* cURL

Example:

```
POST /identify
```

---

## Deployment

The application can be deployed using:

* Render


Example deployed endpoint:

```
https://bitespeed-backend-task-identity-sr3l.onrender.com
```

---

## Author

Madhu T
Backend Developer (Python / FastAPI)
