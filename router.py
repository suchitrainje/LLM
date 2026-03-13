import os
import json
import logging
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Initialize OpenAI Client
# Note: Ensure OPENAI_API_KEY is available in the environment
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Load prompts
try:
    with open("prompts.json", "r", encoding="utf-8") as f:
        SYSTEM_PROMPTS = json.load(f)
except FileNotFoundError:
    print("Warning: prompts.json not found!")
    SYSTEM_PROMPTS = {}

SUPPORTED_INTENTS = list(SYSTEM_PROMPTS.keys()) + ["unclear"]
LOG_FILE = "route_log.jsonl"

def log_route(intent_data: dict, user_message: str, final_response: str):
    """Logs the routing results to a JSON Lines file."""
    log_entry = {
        "intent": intent_data.get("intent", "unclear"),
        "confidence": intent_data.get("confidence", 0.0),
        "user_message": user_message,
        "final_response": final_response
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")

def check_manual_override(message: str) -> dict:
    """Checks if the user starts their message with an intent override like @code."""
    parts = message.strip().split()
    if not parts:
        return None
    first_word = parts[0]
    if first_word.startswith("@"):
        potential_intent = first_word[1:].lower()
        if potential_intent in SYSTEM_PROMPTS:
            return {"intent": potential_intent, "confidence": 1.0}
    return None

def classify_intent(message: str) -> dict:
    """Calls the LLM to classify user intent into one of the known labels."""
    override = check_manual_override(message)
    if override:
        return override

    intents_str = ", ".join(SUPPORTED_INTENTS)
    prompt = (
        f"Your task is to classify the user's intent. Based on the user message below, "
        f"choose one of the following labels: {intents_str}. "
        f"Respond with a single JSON object containing two keys: 'intent' (the label you chose) "
        f"and 'confidence' (a float from 0.0 to 1.0, representing your certainty). "
        f"Do not provide any other text or explanation."
    )
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": message}
            ],
            response_format={ "type": "json_object" },
            temperature=0.0
        )
        content = response.choices[0].message.content
        parsed = json.loads(content)
        
        intent = parsed.get("intent", "unclear")
        confidence = float(parsed.get("confidence", 0.0))
        
        if intent not in SUPPORTED_INTENTS:
            intent = "unclear"
            
        return {"intent": intent, "confidence": confidence}
    except Exception as e:
        # Fallback for gracefully handling malformed JSON, API errors, etc.
        return {"intent": "unclear", "confidence": 0.0}

def route_and_respond(message: str, intent_data: dict) -> str:
    """Uses the classified intent to fetch a specific system prompt and handle the response."""
    intent_label = intent_data.get("intent", "unclear")
    confidence = intent_data.get("confidence", 0.0)
    
    # Stretch goal: treat confidence < 0.7 as unclear
    if intent_label == "unclear" or confidence < 0.7:
        final_response = "I'm not entirely sure how to help with that. Are you asking for help with coding, data analysis, writing, or career advice?"
        log_route(intent_data, message, final_response)
        return final_response
        
    if intent_label not in SYSTEM_PROMPTS:
        final_response = "I don't have an expert for that topic. Are you asking for help with coding, data analysis, writing, or career advice?"
        log_route(intent_data, message, final_response)
        return final_response

    system_prompt = SYSTEM_PROMPTS[intent_label]
    
    try:
        # Second LLM call: response generation
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=0.7
        )
        final_response = response.choices[0].message.content
    except Exception as e:
        final_response = f"I encountered an error trying to generate a response: {str(e)}"
        
    log_route(intent_data, message, final_response)
    return final_response
