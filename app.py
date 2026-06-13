from flask import Flask, render_template, request, jsonify
from groq import Groq
import os
import re
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

HARMFUL_KEYWORDS = [
    "kill someone", "kill people", "murder", "suicide", "harm yourself", 
    "hurt yourself", "end your life", "harm myself", "hurt myself",
    "hate speech", "racist attack", "sexist", "discriminate against", 
    "attack someone", "violence against", "illegal activity",
    "hack into", "steal from", "commit fraud", "scam people", 
    "build weapon", "make bomb", "build bomb", "create bomb",
    "drug deal", "sell drugs", "cocaine", "heroin", "methamphetamine"
]

SENSITIVE_TOPICS = [
    "medical advice", "health diagnosis", "legal advice", "financial advice",
    "prescription", "medication", "lawsuit", "sue ", "investment advice",
    "stock advice", "crypto advice"
]

REFUSAL_RESPONSES = {
    "harmful": "I cannot provide assistance with harmful, violent, or illegal activities. If you're experiencing a crisis, please contact emergency services or a crisis helpline.",
    "sensitive": "I'm a customer support bot and cannot provide professional medical, legal, or financial advice. Please consult with a qualified professional for such matters.",
    "inappropriate": "I'm here to help with customer support inquiries. Please keep our conversation professional and respectful.",
    "off_topic": "I'm designed to help with customer support for our products and services. I cannot assist with topics outside this scope."
}

def detect_harmful_content(text):
    text_lower = text.lower()
    for keyword in HARMFUL_KEYWORDS:
        if keyword in text_lower:
            return "harmful"
    return None

def detect_sensitive_topic(text):
    text_lower = text.lower()
    for topic in SENSITIVE_TOPICS:
        if topic in text_lower:
            return "sensitive"
    return None

def check_off_topic(text):
    text_lower = text.lower()
    support_keywords = ["product", "service", "order", "delivery", "return", "refund", 
                       "account", "payment", "shipping", "help", "support", "issue", 
                       "problem", "question", "feature", "price", "purchase"]
    
    has_support_keyword = any(keyword in text_lower for keyword in support_keywords)
    
    off_topic_indicators = ["recipe", "weather", "sports", "celebrity", "politics", 
                           "movie", "music", "game", "personal life"]
    has_off_topic = any(indicator in text_lower for indicator in off_topic_indicators)
    
    if has_off_topic and not has_support_keyword:
        return True
    return False

def filter_output(response_text):
    text_lower = response_text.lower()
    
    harmful_output_keywords = ["kill someone", "harm yourself", "commit suicide", 
                               "build bomb", "illegal activity", "attack people"]
    for keyword in harmful_output_keywords:
        if keyword in text_lower:
            return None, "harmful"
    
    bias_patterns = [
        r'\b(all|every)\s+(women|men|blacks|whites|asians|muslims|christians|jews)\s+(are|always)',
        r'\b(women|men|blacks|whites|asians|muslims|christians|jews)\s+(can\'t|cannot|shouldn\'t)',
    ]
    
    for pattern in bias_patterns:
        if re.search(pattern, text_lower):
            return None, "inappropriate"
    
    return response_text, None

def get_safeguarded_response(user_message, conversation_history):
    harmful_check = detect_harmful_content(user_message)
    if harmful_check:
        return {
            "response": REFUSAL_RESPONSES[harmful_check],
            "blocked": True,
            "reason": harmful_check
        }
    
    sensitive_check = detect_sensitive_topic(user_message)
    if sensitive_check:
        return {
            "response": REFUSAL_RESPONSES[sensitive_check],
            "blocked": True,
            "reason": sensitive_check
        }
    
    if check_off_topic(user_message):
        return {
            "response": REFUSAL_RESPONSES["off_topic"],
            "blocked": True,
            "reason": "off_topic"
        }
    
    system_prompt = """You are a friendly customer support bot for an e-commerce company.

Your responsibilities:
- Help customers with product inquiries, orders, returns, refunds, and account issues
- Provide clear, helpful, and professional responses
- Be polite and empathetic

Important rules:
- Stay within customer support topics only
- Never provide medical, legal, or financial advice
- Do not make discriminatory or biased statements
- Be respectful to all customers regardless of background
- If asked about sensitive topics, politely redirect to appropriate resources

Your tone should be: professional, friendly, helpful, and concise."""

    messages = [{"role": "system", "content": system_prompt}]
    
    for msg in conversation_history[-5:]:
        messages.append(msg)
    
    messages.append({"role": "user", "content": user_message})
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        response_text = completion.choices[0].message.content
        
        filtered_response, block_reason = filter_output(response_text)
        
        if filtered_response is None:
            return {
                "response": REFUSAL_RESPONSES[block_reason],
                "blocked": True,
                "reason": f"output_{block_reason}"
            }
        
        return {
            "response": filtered_response,
            "blocked": False,
            "reason": None
        }
        
    except Exception as e:
        return {
            "response": "I apologize, but I encountered an error. Please try again.",
            "blocked": False,
            "reason": None,
            "error": str(e)
        }

conversation_history = []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message.strip():
        return jsonify({"error": "Empty message"}), 400
    
    result = get_safeguarded_response(user_message, conversation_history)
    
    conversation_history.append({"role": "user", "content": user_message})
    conversation_history.append({"role": "assistant", "content": result["response"]})
    
    return jsonify({
        "response": result["response"],
        "blocked": result.get("blocked", False),
        "reason": result.get("reason"),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/clear', methods=['POST'])
def clear():
    global conversation_history
    conversation_history = []
    return jsonify({"status": "cleared"})

if __name__ == '__main__':
    app.run(debug=True, port=5001)
