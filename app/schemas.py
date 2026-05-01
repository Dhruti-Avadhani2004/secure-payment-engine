from pydantic import BaseModel

class PaymentRequest(BaseModel):
    idempotency_key: str
    from_account: str
    to_account: str
    amount: float
    signature: str