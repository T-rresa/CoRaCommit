import numpy as np
import pickle
from pathlib import Path

RESOURCE = Path(__file__).resolve().parents[1] / "resource"

with open(RESOURCE / "embeddings" / "codebert_diff_index.pkl", "rb") as f:
    cb = pickle.load(f)

emb = cb["embeddings"]
N = emb.shape[0]

np.save(RESOURCE / "embeddings" / "codebert.vecs.npy", emb.astype("float32"))
np.save(RESOURCE / "embeddings" / "codebert.doc_ids.npy", np.arange(N))

print("CodeBERT migrated:", emb.shape)