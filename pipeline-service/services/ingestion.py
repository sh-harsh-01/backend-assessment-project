import requests
from datetime import datetime
from database import SessionLocal
from models.customer import Customer


def ingest_customers():
    db = SessionLocal()
    page = 1
    limit = 10
    total = 0

    try:
        while True:
            res = requests.get(
                f"http://mock-server:5000/api/customers?page={page}&limit={limit}"
            )

            data = res.json().get("data", [])

            if not data:
                break

            for c in data:
                existing = db.query(Customer).filter(
                    Customer.customer_id == c["customer_id"]
                ).first()

                dob = None
                if c.get("date_of_birth"):
                    dob = datetime.strptime(
                        c["date_of_birth"], "%Y-%m-%d"
                    ).date()

                if existing:
                    existing.first_name = c["first_name"]
                    existing.last_name = c["last_name"]
                    existing.email = c["email"]
                    existing.phone = c["phone"]
                    existing.address = c["address"]
                    existing.date_of_birth = dob
                    existing.account_balance = c["account_balance"]
                else:
                    db.add(Customer(
                        customer_id=c["customer_id"],
                        first_name=c["first_name"],
                        last_name=c["last_name"],
                        email=c["email"],
                        phone=c["phone"],
                        address=c["address"],
                        date_of_birth=dob,
                        account_balance=c["account_balance"],
                        created_at=datetime.fromisoformat(c["created_at"])
                    ))

                total += 1

            db.commit()
            page += 1

    finally:
        db.close()

    return total