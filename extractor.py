import requests
from schema import RepairOrder
MODEL = "qwen2.5:1.5b"
API_URL = "http://localhost:11434/api/generate"
def extract_order(message: str) -> RepairOrder:
    prompt = f"""
    Extract repair order information from the customer message.

    Identify the device, fault, preferred date, contact information
    and whether the message is a new repair order.

    Use null for missing information.
    Do not invent information.
    If the message is not a new repair order, set is_order to false
    and all other fields to null.

    Customer message:
    {message}
    """
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "RepairOrder.model_json_schema()",
    }
    response = requests.post(API_URL, json=payload, timeout=60)
    response.raise_for_status()
    raw_output = response.json()["response"]
    return RepairOrder.model_validate_json(raw_output) 
if __name__ == "__main__":
     message = input("Enter customer message: ")
     record = extract_order(message)
     print(record.model_dump_json(indent=4))