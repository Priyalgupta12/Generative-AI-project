import math
import re
from collections import Counter


class SimpleVectorDB:
    def __init__(self, documents):
        self.documents = documents
        self.document_vectors = [self._text_to_vector(doc["content"]) for doc in documents]

    def _tokenize(self, text):
        return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    def _text_to_vector(self, text):
        return Counter(self._tokenize(text))

    def _cosine_similarity(self, vector_a, vector_b):
        common_words = set(vector_a) & set(vector_b)
        numerator = sum(vector_a[word] * vector_b[word] for word in common_words)

        magnitude_a = math.sqrt(sum(value * value for value in vector_a.values()))
        magnitude_b = math.sqrt(sum(value * value for value in vector_b.values()))

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        return numerator / (magnitude_a * magnitude_b)

    def search(self, query, top_k=3):
        query_vector = self._text_to_vector(query)
        scored_results = []

        for document, document_vector in zip(self.documents, self.document_vectors):
            score = self._cosine_similarity(query_vector, document_vector)
            scored_results.append({"score": score, "document": document})

        scored_results.sort(key=lambda item: item["score"], reverse=True)
        return scored_results[:top_k]
