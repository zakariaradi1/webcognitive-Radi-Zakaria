"""Télécharge une fois le modèle d’embedding correspondant aux vecteurs."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    from sentence_transformers import SentenceTransformer
    report=json.loads((ROOT/'docs/vectorization_report.json').read_text())
    model=SentenceTransformer(report['model'],device='cpu')
    if model.get_sentence_embedding_dimension()!=report['dimensions']:raise ValueError('Dimension incohérente')
    print('Modèle d’embedding disponible. Le serveur peut fonctionner hors ligne.')
    print('Pour le chat : ollama pull qwen2.5:1.5b, puis ollama serve si nécessaire.')
if __name__=='__main__':main()
