import json
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import generate_response
from database import get_connection

# ── Intent Classification ─────────────────────────────────
def classify_intent(message: str) -> str:
    """Pure business logic - no AI needed for intent classification"""
    message_lower = message.lower()

    if any(word in message_lower for word in ["order", "status", "where", "track", "delivery", "shipped"]):
        return "order_status"
    elif any(word in message_lower for word in ["return", "policy", "exchange", "send back"]):
        return "return_policy"
    elif any(word in message_lower for word in ["refund", "money back", "charge", "payment", "cancel"]):
        return "escalate"
    else:
        return "general"

# ── Fetch Order from DB ───────────────────────────────────
def get_order_status(order_id: str) -> dict:
    """Fetch real order data from database"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM b2b_proposals WHERE id = ?", (order_id,))
    order = cursor.fetchone()
    conn.close()

    if order:
        return {
            "found": True,
            "order_id": order_id,
            "company_name": order["company_name"],
            "status": "Processing",
            "created_at": order["created_at"]
        }
    return {"found": False, "order_id": order_id}

# ── Return Policy ─────────────────────────────────────────
RETURN_POLICY = """
Rayeva Return Policy:
- Items can be returned within 30 days of delivery
- Products must be unused and in original packaging
- Eco-friendly products that have been opened cannot be returned for hygiene reasons
- To initiate a return, contact support@rayeva.com with your order ID
- Refunds are processed within 5-7 business days
"""

# ── Log to DB ─────────────────────────────────────────────
def log_conversation(phone_number, user_message, ai_response, intent, escalated=0):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO whatsapp_logs
        (phone_number, user_message, ai_response, intent, escalated)
        VALUES (?, ?, ?, ?, ?)
    ''', (phone_number, user_message, ai_response, intent, escalated))
    conn.commit()
    conn.close()

def log_escalation(phone_number, reason, original_message):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO escalations (phone_number, reason, original_message)
        VALUES (?, ?, ?)
    ''', (phone_number, reason, original_message))
    conn.commit()
    conn.close()

# ── Generate AI Response ──────────────────────────────────
def generate_bot_response(intent: str, user_message: str, context: dict = {}) -> str:
    if intent == "order_status":
        if context.get("found"):
            prompt = f"""You are Rayeva's friendly customer support assistant.
A customer is asking about their order. Here is the order information:
- Order ID: {context['order_id']}
- Company: {context['company_name']}
- Status: {context['status']}
- Created: {context['created_at']}

Customer message: {user_message}

Write a friendly, helpful 2-3 sentence response about their order status.
Do not use markdown or formatting, just plain text."""
        else:
            prompt = f"""You are Rayeva's friendly customer support assistant.
A customer asked about order ID {context.get('order_id', 'unknown')} but it was not found in our system.
Customer message: {user_message}

Write a friendly 2 sentence response apologizing and asking them to verify their order ID.
Do not use markdown or formatting, just plain text."""

    elif intent == "return_policy":
        prompt = f"""You are Rayeva's friendly customer support assistant.
A customer is asking about return policy. Here is our policy:
{RETURN_POLICY}

Customer message: {user_message}

Answer their question using the policy above in 2-3 friendly sentences.
Do not use markdown or formatting, just plain text."""

    elif intent == "escalate":
        return "I understand you have a concern about a refund or payment. I'm connecting you with a human agent right away who will assist you shortly. Please hold on!"

    else:
        prompt = f"""You are Rayeva's friendly customer support assistant for a sustainable commerce platform.
Customer message: {user_message}

Reply in 2-3 friendly, helpful sentences. mention sustainability if relevant.
Do not use markdown or formatting, just plain text."""

    return generate_response(prompt)

# ── Main Handler ──────────────────────────────────────────
def handle_whatsapp_message(phone_number: str, user_message: str) -> str:
    print(f"📱 Message from {phone_number}: {user_message}")

    # Step 1: Classify intent (business logic, no AI)
    intent = classify_intent(user_message)
    print(f"🎯 Intent: {intent}")

    # Step 2: Build context based on intent
    context = {}
    escalated = 0

    if intent == "order_status":
        # Try to extract order ID from message
        words = user_message.split()
        order_id = next((w for w in words if w.isdigit()), "1")
        context = get_order_status(order_id)

    elif intent == "escalate":
        escalated = 1
        log_escalation(phone_number, "refund_request", user_message)
        print(f"🚨 Escalated conversation from {phone_number}")

    # Step 3: Generate AI response
    ai_response = generate_bot_response(intent, user_message, context)

    # Step 4: Log conversation
    log_conversation(phone_number, user_message, ai_response, intent, escalated)

    print(f"🤖 Response: {ai_response}")
    return ai_response