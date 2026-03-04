import json
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import generate_response
from database import get_connection

def load_prompt():
    prompt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                               "prompts", "category_prompt.txt")
    with open(prompt_path, "r") as f:
        return f.read()

def log_to_file(product_name, prompt, response):
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, f"category_log_{datetime.now().strftime('%Y-%m-%d')}.json")
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "product_name": product_name,
        "prompt": prompt,
        "response": response
    }
    
    logs = []
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            logs = json.load(f)
    
    logs.append(log_entry)
    
    with open(log_file, "w") as f:
        json.dump(logs, f, indent=2)

def log_to_db(module, prompt, response):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO ai_logs (module, prompt, response) VALUES (?, ?, ?)",
        (module, prompt, response)
    )
    conn.commit()
    conn.close()

def save_to_db(product_name, product_description, result, raw_response):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO product_categories 
        (product_name, product_description, primary_category, sub_category, seo_tags, sustainability_filters, raw_ai_response)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        product_name,
        product_description,
        result["primary_category"],
        result["sub_category"],
        json.dumps(result["seo_tags"]),
        json.dumps(result["sustainability_filters"]),
        raw_response
    ))
    conn.commit()
    conn.close()

def generate_category_tags(product_name: str, product_description: str) -> dict:
    base_prompt = load_prompt()
    
    full_prompt = f"""{base_prompt}

Now categorize this product:
Product Name: {product_name}
Product Description: {product_description}
"""
    
    print(f"🤖 Generating categories for: {product_name}")
    
    raw_response = generate_response(full_prompt)
    
    # Log to file and DB
    log_to_file(product_name, full_prompt, raw_response)
    log_to_db("category_tagger", full_prompt, raw_response)
    
    # Parse JSON response
    try:
        result = json.loads(raw_response.strip())
    except json.JSONDecodeError:
        # Try to extract JSON if there's extra text
        import re
        json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
        else:
            raise ValueError(f"❌ Could not parse AI response as JSON: {raw_response}")
    
    # Save to database
    save_to_db(product_name, product_description, result, raw_response)
    
    print("✅ Categories generated and saved!")
    return result


if __name__ == "__main__":
    # Test with a sample product
    test_result = generate_category_tags(
        product_name="Bamboo Toothbrush",
        product_description="A biodegradable toothbrush made from 100% organic bamboo handle with soft BPA-free bristles. Plastic-free packaging."
    )
    
    print("\n📦 Result:")
    print(json.dumps(test_result, indent=2))