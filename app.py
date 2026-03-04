from dotenv import load_dotenv
from groq import Groq
from flask import Flask, request, jsonify
import os

load_dotenv()

app = Flask(__name__)

# ── Groq client ──────────────────────────────────────────
def get_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("❌ GROQ_API_KEY not found in .env file!")
    return Groq(api_key=api_key)

def generate_response(prompt: str) -> str:
    client = get_groq_client()
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    return response.choices[0].message.content

# ── Routes ───────────────────────────────────────────────
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Rayeva AI API 🌱",
        "modules": {
            "module_1": "/api/categorize",
            "module_2": "/api/proposal"
        }
    })

@app.route("/api/categorize", methods=["POST"])
def categorize():
    from modules.category_tagger import generate_category_tags

    data = request.get_json()

    # Validation
    if not data:
        return jsonify({"error": "No data provided"}), 400
    if not data.get("product_name"):
        return jsonify({"error": "product_name is required"}), 400
    if not data.get("product_description"):
        return jsonify({"error": "product_description is required"}), 400

    try:
        result = generate_category_tags(
            product_name=data["product_name"],
            product_description=data["product_description"]
        )
        return jsonify({
            "success": True,
            "data": result
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/proposal", methods=["POST"])
def proposal():
    from modules.proposal_generator import generate_proposal

    data = request.get_json()

    # Validation
    if not data:
        return jsonify({"error": "No data provided"}), 400
    if not data.get("company_name"):
        return jsonify({"error": "company_name is required"}), 400
    if not data.get("budget"):
        return jsonify({"error": "budget is required"}), 400
    if not data.get("industry"):
        return jsonify({"error": "industry is required"}), 400
    if not data.get("requirements"):
        return jsonify({"error": "requirements is required"}), 400

    try:
        result = generate_proposal(
            company_name=data["company_name"],
            budget=float(data["budget"]),
            industry=data["industry"],
            requirements=data["requirements"]
        )
        return jsonify({
            "success": True,
            "data": result
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
    
@app.route("/api/impact-report", methods=["POST"])
def impact_report():
    from modules.impact_reporter import generate_impact_report

    data = request.get_json()

    # Validation
    if not data:
        return jsonify({"error": "No data provided"}), 400
    if not data.get("order_id"):
        return jsonify({"error": "order_id is required"}), 400
    if not data.get("company_name"):
        return jsonify({"error": "company_name is required"}), 400
    if not data.get("products") or not isinstance(data["products"], list):
        return jsonify({"error": "products must be a list"}), 400

    try:
        result = generate_impact_report(
            order_id=data["order_id"],
            company_name=data["company_name"],
            products=data["products"]
        )
        return jsonify({
            "success": True,
            "data": result
        }), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/whatsapp/webhook", methods=["POST"])
def whatsapp_webhook():
    from modules.whatsapp_bot import handle_whatsapp_message
    from twilio.twiml.messaging_response import MessagingResponse

    incoming_msg = request.form.get("Body", "").strip()
    phone_number = request.form.get("From", "")

    if not incoming_msg:
        return "No message received", 400

    try:
        ai_response = handle_whatsapp_message(phone_number, incoming_msg)

        # Send response back via Twilio
        resp = MessagingResponse()
        resp.message(ai_response)
        return str(resp), 200

    except Exception as e:
        print(f"❌ WhatsApp webhook error: {e}")
        resp = MessagingResponse()
        resp.message("Sorry, I'm having trouble right now. Please try again later.")
        return str(resp), 200
    
# ── Run ──────────────────────────────────────────────────
if __name__ == "__main__":
    from database import init_db
    init_db()
    app.run(debug=True, port=5000)