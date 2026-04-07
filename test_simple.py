# test_simple.py
import asyncio
import json
import os
from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser  # Changement ici
from langchain_core.prompts import PromptTemplate  # Changement ici

async def test():
    print("🔧 Test simple d'OpenAI...")
    
    # Vérifie que la clé API existe
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERREUR: OPENAI_API_KEY non trouvée dans .env")
        print("   Ajoutez: OPENAI_API_KEY=votre_clé_dans_le_fichier_.env")
        return
    
    print(f"✅ Clé API trouvée: {api_key[:15]}...")
    
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=api_key
    )
    
    # Test simple
    prompt = PromptTemplate.from_template("Réponds simplement: {question}")
    chain = prompt | llm | StrOutputParser()
    
    try:
        result = chain.invoke({"question": "Dis bonjour"})
        print(f"✅ Réponse: {result}")
    except Exception as e:
        print(f"❌ Erreur appel OpenAI: {e}")
        return
    
    print("\n✅ Test réussi ! OpenAI fonctionne.")

if __name__ == "__main__":
    asyncio.run(test())