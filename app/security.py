import hmac
import hashlib
import json

SECRET_KEY = b"supersecretkey"


def canonical_payload(data: dict) -> str:
    """
    ONE single source of truth for signing format
    """
    return json.dumps(
        {
            "amount": data["amount"],
            "from_account": data["from_account"],
            "to_account": data["to_account"]
        },
        separators=(",", ":"),
        sort_keys=True
    )


def generate_signature_from_dict(data: dict) -> str:
    message = canonical_payload(data)
    return hmac.new(
        SECRET_KEY,
        message.encode(),
        hashlib.sha256
    ).hexdigest()


def verify_signature_from_dict(data: dict, signature: str) -> bool:
    expected = generate_signature_from_dict(data)
    return hmac.compare_digest(expected, signature)