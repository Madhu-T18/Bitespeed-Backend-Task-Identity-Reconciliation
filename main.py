from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Contact
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

from database import Base

Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class IdentifyRequest(BaseModel):
    email: Optional[str] = None
    phoneNumber: Optional[str] = None


@app.post("/identify")
def identify(data: IdentifyRequest, db: Session = Depends(get_db)):

    email = data.email
    phone = data.phoneNumber
    contacts = db.query(Contact).filter(
    (Contact.email == email) | (Contact.phoneNumber == phone)
    ).all()

# ADD MERGE LOGIC HERE
    # Case 1: No contact exists
    if not contacts:
        new_contact = Contact(
            email=email,
            phoneNumber=phone,
            linkPrecedence="primary",
            linkedId=None,
        )
        db.add(new_contact)
        db.commit()
        db.refresh(new_contact)

        return {
            "contact": {
                "primaryContactId": new_contact.id,
                "emails": [email] if email else [],
                "phoneNumbers": [phone] if phone else [],
                "secondaryContactIds": []
            }
    
        }
    # ---------------- MERGE PRIMARY CONTACTS LOGIC ----------------

    primary_contacts = []

    for c in contacts:
        if c.linkPrecedence == "primary":
            primary_contacts.append(c)
        else:
            parent = db.query(Contact).filter(Contact.id == c.linkedId).first()
            if parent:
                primary_contacts.append(parent)

    # remove duplicates
    primary_contacts = list({p.id: p for p in primary_contacts}.values())

    if len(primary_contacts) > 1:

        oldest_primary = min(primary_contacts, key=lambda x: x.createdAt)

        for p in primary_contacts:
            if p.id != oldest_primary.id:
                p.linkPrecedence = "secondary"
                p.linkedId = oldest_primary.id
                p.updatedAt = datetime.utcnow()
                db.add(p)

        db.commit()

    # --------------------------------------------------------------
    # Find primary contact
    primary = min(
        contacts,
        key=lambda x: x.createdAt
    )

    primary_id = primary.id if primary.linkPrecedence == "primary" else primary.linkedId

    all_contacts = db.query(Contact).filter(
        (Contact.id == primary_id) | (Contact.linkedId == primary_id)
    ).all()

    emails = set()
    phones = set()
    secondary_ids = []

    for c in all_contacts:
        if c.email:
            emails.add(c.email)
        if c.phoneNumber:
            phones.add(c.phoneNumber)

        if c.linkPrecedence == "secondary":
            secondary_ids.append(c.id)
    

# --------------------------------------------------------------
    # Check if new info exists
    if email not in emails or phone not in phones:
        new_secondary = Contact(
            email=email,
            phoneNumber=phone,
            linkedId=primary_id,
            linkPrecedence="secondary",
            createdAt=datetime.utcnow(),
            updatedAt=datetime.utcnow()
        )
        db.add(new_secondary)
        db.commit()
        db.refresh(new_secondary)

        secondary_ids.append(new_secondary.id)

        if email:
            emails.add(email)
        if phone:
            phones.add(phone)

    return {
        "contact": {
            "primaryContactId": primary_id,
            "emails": list(emails),
            "phoneNumbers": list(phones),
            "secondaryContactIds": secondary_ids
        }
    }