# Repair Order Extraction

## Overview
This project pulls structured repair order information out of customer messages by using a language model that runs locally on your computer.  

The goal goes beyond pulling data; it also checks how reliably the model works, spots repeated mistakes and uses those findings to improve the project.  

The project relies on Python, Ollama, Qwen 2.5 (1.5B) and Pydantic and it runs locally so you do not need a paid API or an API key. 
## Project Structure
- `schema.py` - Defines the repair order schema and validation rules.
- `extractor.py` - Extracts information from customer messages using Ollama and validates the output.
- `evaluate.py` - Compares predicted records against expected records and calculates field-level accuracy.
- `data/messages.json` - Contains 30 customer messages and their expected records.
- `results/baseline.json` - Initial evaluation results.
- `results/improved.json` - Evaluation results after improvements.
- `requirements.txt` - Project dependencies.

## Installation and Usage

### Prerequisites

- Python 3.13
- Git
- Ollama (https://ollama.com/download)

### 1. Clone the repository

```bash
git clone https://github.com/dalina-baraliu/repair-order-extraction.git
cd repair-order-extraction
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Download the model

```bash
ollama pull qwen2.5:1.5b
```

Make sure Ollama is running. If necessary, start it in a separate terminal:

```bash
ollama serve
```

### 5. Extract a single repair order

```bash
python extractor.py
```

Enter a customer message when prompted.

### 6. Run the evaluation

```bash
python evaluate.py
```

## Schema and Validation

Each repair order contains five required fields:

| Field | Data type |
|---|---|
| device | String or null |
| fault | String or null |
| preferred_date | String or null |
| contact | String or null |
| is_order | Boolean |

I chose Pydantic because it provides runtime validation and automatically generates a JSON schema that can be passed directly to Ollama.


## Dataset

The dataset consists of 30 customer messages, including 22 repair orders and 8 non-orders. It includes clear requests, missing information, spelling mistakes, informal language, uncertain faults, cancellations and general inquiries.

When annotating the messages, I used the following rules:

- Missing information is represented by null.
- Device brands and models are preserved when mentioned.
- Faults describe reported symptoms rather than assumed diagnoses.
- Relative dates are preserved.
- The latest preferred date is used when a customer changes their mind.
- Only new repair requests are classified as orders.
- For non-orders, all remaining fields should be null.

## Evaluation Method
Each predicted field is compared individually against its expected value using normalized exact matching. Capitalization and unnecessary whitespace are ignored.

Field accuracy is calculated as:

    Accuracy = (Correct predictions / Total messages) * 100

If a record fails schema validation, it is rejected and all five fields are counted as incorrect. API failures are handled separately.

The expected records, predictions and incorrect fields are saved in JSON files for further analysis.

## Results
The table below compares an intermediate prompt-only evaluation with the final evaluation after adding contact grounding. Both runs used the same dataset.

| Field | Before grounding | After grounding |
|---|---:|---:|
| Device | 63.33% | 63.33% |
| Fault | 40.00% | 40.00% |
| Preferred date | 70.00% | 73.33% |
| Contact | 33.33% | 93.33% |
| Is order | 83.33% | 80.00% |
| Overall accuracy | 58.00% | 70.00% |

The final evaluation produced 30 schema-valid records with no schema rejections.

The largest improvement was in contact extraction. However, not every field improved, and the model still makes factual and classification errors.
## Error Analysis and Improvements

### Incorrect order classification

During the initial evaluation, I noticed that the model frequently
classified genuine repair requests as non-orders, even when it
successfully extracted other information.

To address this, I refined the prompt to explain more clearly what
constitutes a new repair order. I specified that informal requests
and requests with missing details can still be orders, while general
inquiries, cancellations and status updates are not new orders.

This improved the recognition of genuine repair requests, although
some non-orders are still incorrectly classified.

### Fabricated contact information

The model frequently generated phone numbers and placeholder values
when the customer had not provided any contact information.

I initially tried to reduce this through clearer prompt instructions,
but the problem persisted. I then implemented a programmatic
grounding check to reduce fabricated contact information.

## Additional Feature: Contact Grounding
I added contact grounding because the evaluation showed that relying
entirely on the model's instructions was insufficient.

The check verifies whether the extracted contact information appears
in the original customer message. If the value is empty or does not
appear in the message, it is replaced with null.

The check is performed after schema validation and before returning
the final record.

This reduces fabricated contact information without relying entirely
on the language model.

## Design Decisions
I chose Ollama and a lightweight local model because they are free and do not require external API credentials.

I separated the schema, extraction and evaluation logic into different files to keep the implementation simple and readable.

I chose normalized exact matching because it provides a transparent and consistent way to measure accuracy.

I decided not to include a graphical interface, database or additional
language models to keep the project focused on extraction reliability
and evaluation within the suggested time frame.

## Limitations and Future Improvements
Schema validation ensures that the output has the correct structure, but it does not guarantee factual correctness. The model can still invent device names or dates and incorrectly classify messages.

The contact grounding check reduces fabricated information, but it does not verify that a matching value is actually a valid phone number or email address.

Another limitation is that exact matching counts equivalent descriptions, such as "cracked screen" and "screen is cracked", as incorrect.

The same dataset was used to identify mistakes and evaluate improvements, so the results do not establish performance on unseen messages.

With more time, I would:

- Add stronger phone number and email validation.
- Extend grounding checks to other fields.
- Evaluate performance on a separate, unseen dataset.
- Explore semantic matching for fault descriptions.
- Add automated tests for schema validation and extraction safeguards.

## AI Assistance
I used ChatGPT to help plan the project and refine the extraction prompt based on evaluation results.

I also used GitHub Copilot for debugging.

I reviewed the AI-generated suggestions, adapted them where necessary,
and ran the evaluations locally to assess the effectiveness of the changes.