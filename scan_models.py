import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

print("Recherche des modèles disponibles...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"-> MODÈLE TROUVÉ : {m.name}")
except Exception as e:
    print(f"Erreur lors du scan : {e}")