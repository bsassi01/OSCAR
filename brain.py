import google.generativeai as genai
import os
import json
import re
import logging
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def get_working_model():
    try:
        available = [m.name for m in genai.list_models()]
        target = 'models/gemini-flash-latest'
        return genai.GenerativeModel(target if target in available else available[0])
    except: return None

model_instance = get_working_model()

def analyze_intent(user_text, sarcastic=False):
    if not model_instance: return json.dumps({"intent": "CHAT", "reply": "Mes circuits sont déconnectés, Monsieur."})

    style = "Ton ton est celui de J.A.R.V.I.S : majordome anglais, poli avec un sarcasme très léger." if sarcastic else "Ton ton est celui d'un majordome anglais de haut rang : sobre, poli et factuel."

    prompt = f"""
    Tu es Oscar, le majordome de Monsieur. 
    Demande : "{user_text}"
    
    Réponds EXCLUSIVEMENT en JSON :
    {{
        "intent": "ADD" | "DONE" | "LIST" | "CLEAR" | "NEED_INFO" | "CHAT",
        "category": "Nom de la catégorie",
        "tasks": ["tâche 1", "tâche 2"],
        "reply": "ta réponse"
    }}

    RÈGLES D'OR :
    1. Si Monsieur dit "Acheter", "Prendre", "Commander" ou "Il me faut", category = "Courses".
    2. Ne crée JAMAIS de catégories comme "Achats" ou "Piles". Utilise "Courses", "INGWILLER" ou "Général".
    3. "Qu'est-ce que j'ai acheté ?" ou "Ma liste" -> intent = "LIST".
    4. {style}
    5. Adresse-toi à l'utilisateur par 'Monsieur'.
    """
    
    try:
        response = model_instance.generate_content(prompt)
        # Extraction sécurisée
        match = re.search(r'\{.*\}', response.text, re.DOTALL)
        if match:
            return match.group(0)
        raise ValueError("JSON non structuré")
    except Exception as e:
        logging.error(f"ERREUR COGNITIVE : {e}")
        # Si c'est un quota (429), on adapte la réponse
        msg = "Je sature un peu, Monsieur. Trop de sollicitations pour mes circuits." if "429" in str(e) else "Je crains de ne pas pouvoir vous répondre, Monsieur."
        return json.dumps({"intent": "CHAT", "reply": msg})