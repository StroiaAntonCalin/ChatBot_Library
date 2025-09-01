"""
Ruleaza:
    python -m scripts.init_vector_store
"""
from src.rag_store import reset_and_populate

if __name__ == "__main__":
    n = reset_and_populate()
    print(f"✅ Vector store initializat cu {n} carti.")
