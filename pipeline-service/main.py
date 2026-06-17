from fastapi import FastAPI, HTTPException
from database import Base, engine, SessionLocal
from models.customer import Customer
from services.ingestion import ingest_customers

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.post("/api/ingest")
def ingest():
    count = ingest_customers()
    return {"status": "success", "records_processed": count}


@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10):
    db = SessionLocal()
    try:
        offset = (page - 1) * limit

        customers = db.query(Customer).offset(offset).limit(limit).all()
        total = db.query(Customer).count()

        return {
            "data": [
                {
                    "customer_id": c.customer_id,
                    "first_name": c.first_name,
                    "last_name": c.last_name,
                    "email": c.email,
                    "phone": c.phone,
                    "address": c.address,
                    "date_of_birth": str(c.date_of_birth),
                    "account_balance": float(c.account_balance),
                    "created_at": str(c.created_at),
                }
                for c in customers
            ],
            "total": total,
            "page": page,
            "limit": limit,
        }
    finally:
        db.close()


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str):
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(
            Customer.customer_id == customer_id
        ).first()

        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        return {
            "customer_id": customer.customer_id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "date_of_birth": str(customer.date_of_birth),
            "account_balance": float(customer.account_balance),
            "created_at": str(customer.created_at),
        }
    finally:
        db.close()