import requests
from schema import RepairOrder
MODEL = "qwen2.5:1.5b"
API_URL = "http://localhost:11434/api/generate"
def extract_order(message: str) -> RepairOrder:
    prompt = f"""
    Extract repair order information from the customer message.

    Order classification:
    - Set is_order to true if the customer wants a device repaired.
    - Informal and indirect repair requests are also orders.
    - Missing details do not mean that a message is not an order.
    - General inquiries, status updates, cancellations, rescheduling
    and thank-you messages are not new repair orders.
    - If is_order is false, set all other fields to null.

    Extraction rules:
    - device: Include the brand and model if provided.
    - fault: Extract the reported symptom using the customer's
    wording where possible. Do not guess the cause.
    If no specific symptom is described, use null.
    - preferred_date: Extract the preferred drop-off date.
    If the customer changes their preference, use the latest one.
    Keep relative dates and exclude the time of day.
    - contact: Extract only an explicitly provided phone number
    or email address. Copy it exactly.

    Correct obvious spelling mistakes and abbreviations without
    changing the meaning.

    Use JSON null for missing information, not the string "null",
    "unknown", "not provided", or an empty string.

    Never invent information.

    Customer message:
    {message}
    """
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": RepairOrder.model_json_schema()
    }
    response = requests.post(API_URL, json=payload, timeout=60)
    response.raise_for_status()
    raw_output = response.json()["response"]
    record = RepairOrder.model_validate_json(raw_output)

    if record.contact is not None:
        if not record.contact.strip() or record.contact not in message:
            record.contact = None

    return RepairOrder.model_validate(record.model_dump())
if __name__ == "__main__":
     message = input("Enter customer message: ")
     record = extract_order(message)
     print(record.model_dump_json(indent=4))