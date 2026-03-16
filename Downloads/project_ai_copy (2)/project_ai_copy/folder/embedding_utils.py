from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class EmbeddingEngine:

    def __init__(self, modules):
        # Load model once
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.modules = modules
        self.module_embeddings = self.model.encode(modules)

    def generate_modules(self, project_description, top_k=6, threshold=0.35):

        project_embedding = self.model.encode(project_description)

        similarities = cosine_similarity(
            [project_embedding],
            self.module_embeddings
        )[0]

        sorted_indices = np.argsort(similarities)[::-1]

        selected_modules = []

        for idx in sorted_indices:
            if similarities[idx] >= threshold:
                selected_modules.append(self.modules[idx])
            if len(selected_modules) >= top_k:
                break

        return selected_modules