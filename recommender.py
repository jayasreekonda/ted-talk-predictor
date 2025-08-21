import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TEDRecommender:
    def __init__(self, data_path="ted_main.csv"):
        self.df = pd.read_csv(data_path)
        self.df.dropna(subset=['title', 'description'], inplace=True)
        self.df['description'] = self.df['description'].fillna('')
        # TF-IDF Setup
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df['description'])
        self.cosine_sim = cosine_similarity(self.tfidf_matrix, self.tfidf_matrix)

    def recommend(self, title, top_n=10):
        # prevents invalid titles
        if title not in self.df['title'].values:
            return None
        
        idx = self.df[self.df['title'] == title].index[0]
        sim_scores = list(enumerate(self.cosine_sim[idx]))

        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:top_n+1]
        indices = [i[0] for i in sim_scores]
        return self.df.iloc[indices][[
            'title',
            'main_speaker',
            'description',
            'tags',
            'views',
            'event',
            'duration',
            'published_date',
            'ratings',
            'url'  # ✅ Added
        ]]

    def search_by_keyword(self, query, top_n=5):
        filtered_df = self.df[self.df['description'].str.contains(query, case=False, na=False)]
        if filtered_df.empty:
            return None
        return filtered_df[[
            'title',
            'main_speaker',
            'description',
            'tags',
            'views',
            'event',
            'duration',
            'published_date',
            'ratings',
            'url'  # ✅ Added
        ]]
