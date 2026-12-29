"""Exercise the actual NumPy/FAISS boundary, without Ollama or user files."""
import numpy as np
import faiss

from services.search import semantic_search as search


def test_vector_index_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(search, "DATA_DIR", tmp_path)
    monkeypatch.setattr(search, "FAISS_MANIFEST_PATH", tmp_path / "manifest.json")
    monkeypatch.setattr(search, "FAISS_INDEX_PATH", tmp_path / "legacy.index")
    monkeypatch.setattr(search, "FAISS_MAP_PATH", tmp_path / "legacy.pkl")
    monkeypatch.setattr(search, "_embed_model", "synthetic-embedding")
    monkeypatch.setattr(search, "_index", faiss.IndexFlatIP(3))
    monkeypatch.setattr(search, "_id_map", [{"file_id": 1}, {"file_id": 2}])

    vectors = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float32)
    search._index.add(vectors)
    assert search._save_index() is True

    search._index = None
    search._id_map = []
    assert search._load_index(3) is True
    scores, indices = search._index.search(vectors[:1], 2)
    assert indices.tolist() == [[0, 1]]
    np.testing.assert_allclose(scores, [[1.0, 0.0]])
    assert search._id_map == [{"file_id": 1}, {"file_id": 2}]
