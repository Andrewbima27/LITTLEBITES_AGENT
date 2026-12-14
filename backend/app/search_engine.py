from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.data_loader import get_food_list


# Kategori awal yang digunakan dalam prototipe.
# Kategori ini merupakan klasifikasi tim,
# bukan klasifikasi resmi dari Bapanas atau WHO.
CATEGORY_MAPPING = {
    "Apel": "buah",
    "Bayam": "sayuran",
    "Beras": "serealia",
    "Daging Ayam": "pangan hewani",
    "Daging Sapi": "pangan hewani",
    "Ikan Bandeng": "pangan hewani ikan",
    "Ikan Kembung": "pangan hewani ikan",
    "Ikan Lele": "pangan hewani ikan",
    "Ikan Mujair": "pangan hewani ikan",
    "Ikan Tongkol": "pangan hewani ikan",
    "Ikan Tuna": "pangan hewani ikan",
    "Jagung Segar": "serealia",
    "Jeruk": "buah",
    "Kacang Kedelai": "kacang-kacangan",
    "Kacang Panjang": "sayuran",
    "Kacang Tanah": "kacang-kacangan",
    "Kentang": "umbi-umbian",
    "Pepaya": "buah",
    "Pisang": "buah",
    "Telur Ayam": "pangan hewani",
    "Ubi Jalar": "umbi-umbian",
    "Wortel": "sayuran"
}


class FoodSearchEngine:

    def __init__(self):
        self.foods = get_food_list()

        self.documents = [
            f"{food} {CATEGORY_MAPPING.get(food, '')}"
            for food in self.foods
        ]

        self.vectorizer = TfidfVectorizer()

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.documents
        )

    def search(self, query: str, top_n: int = 5):

        query = query.strip()

        if not query:
            return []

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix
        ).flatten()

        results = []

        for index, score in enumerate(scores):
            if score > 0:
                results.append({
                    "food_name": self.foods[index],
                    "category": CATEGORY_MAPPING.get(
                        self.foods[index],
                        "belum dikategorikan"
                    ),
                    "similarity_score": round(float(score), 6)
                })

        results.sort(
            key=lambda item: item["similarity_score"],
            reverse=True
        )

        return results[:max(1, min(top_n, 22))]


food_search_engine = FoodSearchEngine()
