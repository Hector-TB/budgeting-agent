import json
import os

from config.API_config import client, HAIKU_MODEL

CATEGORIES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
'data', 'categories.json')

def categorise(descriptions, categories):
    response = client.messages.create(
        model=HAIKU_MODEL,
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": f"""Categorise each merchant into one of: Groceries, Dining, 
        Transport, Entertainment, Health, Shopping, Bills, Education, Income, ATM/Cash, 
        Other.\n\nMerchants:\n{json.dumps(list(descriptions))}"""
        }],
        output_config={
            "format": {
                "type": "json_schema",
                "schema": {
                    "type": "object",
                    "properties": {
                        "categories": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "merchant": {"type": "string"},
                                    "category": {"type": "string"}
                                },
                                "required": ["merchant", "category"],
                                "additionalProperties": False
                            }
                        }
                    },
                    "required": ["categories"],
                    "additionalProperties": False
                }
            }
        }
    )

    result = json.loads(response.content[0].text)
    new_mappings = {item["merchant"]: item["category"] for item in result["categories"]}

    categories.update(new_mappings)
    
    os.makedirs(os.path.dirname(CATEGORIES_PATH), exist_ok=True)

    with open(CATEGORIES_PATH, 'w') as f:
        json.dump(categories, f, indent=4)

def get_categories(trx):
    try:
        with open(CATEGORIES_PATH, 'r') as f:
            categories = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        categories = {}

    all_desc = set(trx['Description'].unique())
    done_desc = set(categories.keys())
    new_desc = all_desc - done_desc

    if len(new_desc) > 0:
        categorise(new_desc, categories)
        
    trx['Category'] = trx['Description'].map(categories)

    return trx

