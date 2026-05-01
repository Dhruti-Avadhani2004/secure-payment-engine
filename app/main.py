from fastapi import FastAPI, HTTPException
from app.schemas import PaymentRequest
from app.security import verify_signature_from_dict
import uuid
import json

app = FastAPI(title="Secure Payment Engine")

# In-memory stores (MVP level)
transactions = {}
idempotency_store = {}


# -------------------------
# HEALTH CHECK
# -------------------------
@app.get("/")
def home(): 
    return {
        "status": "running",
        "service": "Secure Payment Engine",
        "version": "1.0"
    }


# -------------------------
# PAYMENT ENDPOINT
# -------------------------
@app.post("/pay")
def pay(request: PaymentRequest):

    # 1. Idempotency check (prevents double payment)
    if request.idempotency_key in idempotency_store:
        return idempotency_store[request.idempotency_key]

    # 2. Build canonical string for signing
    # raw_data = f"{request.from_account}{request.to_account}{request.amount}"

#     raw_data = json.dumps(
#     {
#         "amount": request.amount,
#         "from_account": request.from_account,
#         "to_account": request.to_account
#     },
#     separators=(",", ":"),
#     sort_keys=True
# )
    payload = {
    "amount": request.amount,
    "from_account": request.from_account,
    "to_account": request.to_account
    }

    if not verify_signature_from_dict(payload, request.signature):
        raise HTTPException(
            status_code=403,
            detail="Invalid request signature (tampering detected)"
        )

    # 3. Verify request integrity (HMAC)
    # if not verify_signature(raw_data, request.signature):
    #     raise HTTPException(
    #         status_code=403,
    #         detail="Invalid request signature (tampering detected)"
    #     )


    # 4. Create transaction
    tx_id = str(uuid.uuid4())

    transaction = {
        "transaction_id": tx_id,
        "from_account": request.from_account,
        "to_account": request.to_account,
        "amount": request.amount,
        "status": "SUCCESS"
    }


    # 5. Persist (in-memory for now)
    transactions[tx_id] = transaction
    idempotency_store[request.idempotency_key] = transaction

    return transaction


# -------------------------
# DEBUG ENDPOINT (optional but useful)
# -------------------------
@app.get("/transactions")
def get_transactions():
    return transactions