"""
Script de teste rápido — roda fora do FastAPI para validar as chaves e APIs.

Uso:
    python test_apis.py caminho/para/sua_pimenta.jpg
"""
import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

PLANTNET_API_KEY = os.getenv("PLANTNET_API_KEY", "")
KINDWISE_API_KEY = os.getenv("KINDWISE_API_KEY", "")


async def main(image_path: str):
    path = Path(image_path)
    if not path.exists():
        print(f"[ERRO] Arquivo não encontrado: {image_path}")
        sys.exit(1)

    image_bytes = path.read_bytes()
    print(f"[INFO] Imagem carregada: {path.name} ({len(image_bytes) / 1024:.1f} KB)\n")

    # --- PlantNet ---
    if PLANTNET_API_KEY:
        print("=" * 50)
        print("PLANTNET — Identificação de Espécie")
        print("=" * 50)
        from services.plantnet_service import identify_plant
        try:
            result = await identify_plant(image_bytes, path.name, PLANTNET_API_KEY)
            if result["identified"]:
                print(f"  Nome científico : {result['scientific_name']}")
                print(f"  Nomes comuns    : {', '.join(result['common_names'][:3]) or '—'}")
                print(f"  Família         : {result['family']}")
                print(f"  Confiança       : {result['confidence']}%")
                print("\n  Top 4 resultados:")
                for i, r in enumerate(result.get("top_results", []), 1):
                    print(f"    {i}. {r['scientific_name']} ({r['confidence']}%)")
            else:
                print(f"  [!] Não identificado: {result.get('error', '')}")
        except Exception as e:
            print(f"  [ERRO] {e}")
    else:
        print("[AVISO] PLANTNET_API_KEY não configurada, pulando PlantNet.\n")

    print()

    # --- Kindwise ---
    if KINDWISE_API_KEY:
        print("=" * 50)
        print("KINDWISE — Diagnóstico de Doenças")
        print("=" * 50)
        from services.kindwise_service import diagnose_disease
        try:
            result = await diagnose_disease(image_bytes, KINDWISE_API_KEY)
            status = "SAUDÁVEL" if result["is_healthy"] else "PROBLEMAS DETECTADOS"
            print(f"  Status     : {status}")
            print(f"  Prob. saúde: {result['healthy_probability']}%")
            if result.get("diseases"):
                print("\n  Doenças encontradas:")
                for d in result["diseases"]:
                    print(f"    • {d['name']} ({d['probability']}%)")
                    if d.get("cause"):
                        print(f"      Causa: {d['cause']}")
            else:
                print("  Nenhuma doença detectada.")
        except Exception as e:
            print(f"  [ERRO] {e}")
    else:
        print("[AVISO] KINDWISE_API_KEY não configurada, pulando Kindwise.\n")

    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python test_apis.py <caminho_da_imagem>")
        print("Exemplo: python test_apis.py ../minha_pimenta.jpg")
        sys.exit(1)

    asyncio.run(main(sys.argv[1]))
