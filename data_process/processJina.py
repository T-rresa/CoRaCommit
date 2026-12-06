import numpy as np
import pickle
from pathlib import Path

RESOURCE = Path(__file__).resolve().parents[1] / "resource"

with open(RESOURCE / "embeddings" / "jina_diff_index_fixed.pkl", "rb") as f:
    jina = pickle.load(f)

emb = jina["embeddings"]
N = emb.shape[0]

doc_ids = np.arange(N)

np.save(RESOURCE / "embeddings" / "jina.vecs.npy", emb.astype("float32"))
np.save(RESOURCE / "embeddings" / "jina.doc_ids.npy", doc_ids)

print("Jina migrated:", emb.shape)