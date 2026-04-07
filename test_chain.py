# test_chain.py
import asyncio
import json
import sys
import os

# Ajoutez le chemin racine
sys.path.insert(0, os.path.dirname(__file__))

# Importez directement depuis le fichier à la racine, pas depuis api/app/chains
from api.app.chains.chain_final import invoke, ChatRequest

async def test():
    print("=" * 60)
    print("🧪 TEST DE LA CHAIN COMPLETE AVEC OPENAI")
    print("=" * 60)
    
    # Topologie simple
    topology = {
        "node_info": [
            {
                "node_id": "pc1",
                "name": "PC1",
                "node_type": "vpcs",
                "ports": [{"name": "Ethernet0", "port_number": 0, "link_type": "ethernet"}]
            },
            {
                "node_id": "pc2",
                "name": "PC2",
                "node_type": "vpcs",
                "ports": [{"name": "Ethernet0", "port_number": 0, "link_type": "ethernet"}]
            }
        ],
        "link_info": []
    }
    
    request = ChatRequest(
        chat_history=[],
        topology=json.dumps(topology),
        question="Connect PC1 to PC2 with IP addresses 192.168.1.10 and 192.168.1.11"
    )
    
    print(f"\n📝 Question: {request.question}")
    print(f"📊 Topologie: {len(topology['node_info'])} équipements")
    print("\n⏳ Traitement en cours... (peut prendre 10-20 secondes)")
    print("-" * 60)
    
    try:
        results = await invoke(request)
        
        print("\n✅ RÉSULTATS REÇUS !")
        print("=" * 60)
        
        for i, result in enumerate(results, 1):
            print(f"\n📌 Équipement {i}: {result.get('device', 'Unknown')}")
            print(f"   💬 Commentaire: {result.get('comment', 'Aucun')}")
            print(f"   📟 Commande: {result.get('command', 'Aucune')[:200]}")
            if len(result.get('command', '')) > 200:
                print(f"   ... (suite tronquée)")
        
        print("\n" + "=" * 60)
        print(f"✅ Total: {len(results)} équipements configurés")
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())