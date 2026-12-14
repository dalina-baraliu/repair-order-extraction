import json
from extractor import extract_order
from pydantic import ValidationError
import requests

with open("data/messages.json", "r") as f:
    messages = json.load(f)

fields = [
    "device", 
    "fault", 
    "preferred_date", 
    "contact", 
    "is_order"
]
correct_count = {
    "device": 0,
    "fault": 0, 
    "preferred_date": 0,
    "contact": 0,      
    "is_order": 0
}
results = []
rejected_count = 0
total = len(messages)

def normalize(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return " ".join(value.lower().split()) 
    return value
for item in messages:
    message = item["message"]
    expected = item["expected"]
    print(f"Evaluating message: {item['id']}/{total}...")
    error = None

    try:
        predicted = extract_order(message).model_dump()
        wrong_fields = []
        for field in fields:
            expected_value = normalize(expected[field])
            actual_value = normalize(predicted[field])
            if expected_value != actual_value:
                wrong_fields.append(field)
            else:
                correct_count[field] += 1

    except ValidationError as e:
          rejected_count += 1
          predicted = None
          wrong_fields = fields.copy()
          error = str(e)
    except requests.exceptions.RequestException as e:
          print(f"Ollama API error: {e}")
          raise
    results.append({
        "id": item["id"],
        "message": message,
        "expected": expected,
        "actual": predicted,
        "wrong_fields": wrong_fields,
        "error": error
    })
    
for field in fields:
    correct = correct_count[field]
    accuracy = correct / total * 100
    print(f"{field}: {correct}/{total} ({accuracy:.2f}%)")

print(f"\nTotal messages: {total}")
print(f"Valid records: {total - rejected_count}")
print(f"Rejected records: {rejected_count}")

with open ("results/baseline.json", "w") as f:
    json.dump(results, f, indent=4)

print("\nEvaluation results saved to results/baseline.json")