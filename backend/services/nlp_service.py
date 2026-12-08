
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

class NLPService:

    @staticmethod
    def extract_keywords(chunks, top_n=15):
        """
        Extract important keywords from a research paper
        using TF-IDF.
        """

        documents = [
            chunk.get("content", "").strip()
            for chunk in chunks
            if chunk.get("content", "").strip()
        ]

        if not documents:
            return []

        custom_stop_words = set(ENGLISH_STOP_WORDS).union({
            "vol", "pp", "doi", "using",
            "fig", "figure", "table",
            "et", "al", "ieee", "cl"
        })

        vectorizer = TfidfVectorizer(
            stop_words=list(custom_stop_words),
            token_pattern=r"(?u)\b[a-zA-Z]{2,}\b",
            ngram_range=(1, 2),
            max_features=5000
        )

        try:
            tfidf_matrix = vectorizer.fit_transform(documents)
        except ValueError:
            return []

        terms = vectorizer.get_feature_names_out()

        scores = tfidf_matrix.mean(axis=0).A1

        ranked_keywords = sorted(
            zip(terms, scores),
            key=lambda item: item[1],
            reverse=True
        )

        return [
            {
                "keyword": keyword,
                "score": round(float(score), 4)
            }
            for keyword, score in ranked_keywords[:top_n]
        ]
