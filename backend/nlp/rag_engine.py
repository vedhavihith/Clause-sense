"""TF-IDF based local RAG retrieval engine for document Q&A."""
from typing import List, Dict, Optional

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    _HAS_SKLEARN = True
except ImportError:
    _HAS_SKLEARN = False


class LocalRAGEngine:
    def __init__(self):
        self.chunks = []  # type: List[Dict]

    def add_document_chunks(self, document_id: str, filename: str, text: str, clauses: List[Dict]):
        self.remove_document_chunks(document_id)
        if clauses:
            for c in clauses:
                body = (c.get("text") or "").strip()
                if not body:
                    continue
                self.chunks.append({
                    "document_id": document_id,
                    "filename": filename,
                    "page": c.get("page", 1),
                    "section": "{} ({})".format(c.get("clause_id", "C"), c.get("heading", "Clause")),
                    "text": body,
                })
        elif text and text.strip():
            for i in range(0, len(text), 600):
                snippet = text[i:i + 600].strip()
                if snippet:
                    self.chunks.append({
                        "document_id": document_id,
                        "filename": filename,
                        "page": 1,
                        "section": "Chunk {}".format(i // 600 + 1),
                        "text": snippet,
                    })

    def remove_document_chunks(self, document_id: str):
        self.chunks = [c for c in self.chunks if c.get("document_id") != document_id]

    def _retrieve(self, question: str, pool: List[Dict], top_k: int = 3):
        if _HAS_SKLEARN and pool:
            corpus = [c["text"] for c in pool] + [question]
            vec = TfidfVectorizer(stop_words="english")
            mat = vec.fit_transform(corpus)
            sims = cosine_similarity(mat[-1], mat[:-1]).flatten()
            ranked = sorted(enumerate(sims), key=lambda x: -x[1])
            return [(pool[i], float(s)) for i, s in ranked[:top_k] if s > 0.0]

        q_words = set(question.lower().split())
        scored = []
        for c in pool:
            c_words = set(c["text"].lower().split())
            overlap = len(q_words & c_words)
            if overlap > 0:
                scored.append((c, overlap / float(max(1, len(q_words)))))
        scored.sort(key=lambda x: -x[1])
        return scored[:top_k]

    def answer_question(self, question: str, scope: Optional[str] = "all") -> Dict:
        if scope and scope != "all":
            pool = [c for c in self.chunks if c["document_id"] == scope]
            if not pool:
                pool = self.chunks
        else:
            pool = self.chunks

        if not pool:
            return {
                "question": question,
                "answer": "No documents are loaded yet. Please upload a document or load the sample contract first.",
                "confidence": 0.0,
                "sources": [],
            }

        hits = self._retrieve(question, pool, top_k=3)
        if not hits:
            return {
                "question": question,
                "answer": "No matching clauses were found for that question in the indexed document(s).",
                "confidence": 0.2,
                "sources": [],
            }

        top_chunk, top_score = hits[0]
        snippet = top_chunk["text"]
        if len(snippet) > 400:
            snippet = snippet[:397].rstrip() + "..."
        confidence = min(0.95, max(0.35, round(0.35 + top_score * 0.65, 2)))

        sources = []
        for chunk, _ in hits:
            s_text = chunk["text"]
            if len(s_text) > 220:
                s_text = s_text[:217].rstrip() + "..."
            sources.append({
                "filename": chunk["filename"],
                "page": chunk["page"],
                "section": chunk["section"],
                "snippet": s_text,
            })

        return {
            "question": question,
            "answer": "According to {} ({}): {}".format(top_chunk["filename"], top_chunk["section"], snippet),
            "confidence": confidence,
            "sources": sources,
        }


global_rag_engine = LocalRAGEngine()
