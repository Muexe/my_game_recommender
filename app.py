from flask import Flask, render_template, request
from sentence_transformers import SentenceTransformer, util
from deep_translator import GoogleTranslator
import pandas as pd

app = Flask(__name__)

# CSV dosyasını yükle
df = pd.read_csv(r"C:\Users\mumi5\OneDrive\Masaüstü\my_game_recommender\steam_games_with_desc.csv")
df = df[df['description'].notna()].reset_index(drop=True)

# Sentence-BERT modeli yükle
model = SentenceTransformer('paraphrase-MiniLM-L6-v2')
embeddings = model.encode(df['description'].tolist(), convert_to_tensor=True)

@app.route('/', methods=['GET', 'POST'])
def home():
    recommendations = []
    if request.method == 'POST':
        dream_game = request.form.get('dream_text', '')
        if dream_game:
            # Türkçe -> İngilizce çevir
            dream_game_en = GoogleTranslator(source='auto', target='en').translate(dream_game)
            
            # Kullanıcı metnini encode et
            user_vec = model.encode([dream_game_en], convert_to_tensor=True)
            
            # Benzerlik hesapla
            sim_scores = util.cos_sim(user_vec, embeddings)[0]
            
            # En yüksek 5 skor (numpy int'e çeviriyoruz)
            top_indices = sim_scores.argsort(descending=True).cpu().numpy()[:5]
            
            for idx in top_indices:
                game = {
                    "name": df.iloc[int(idx)]['name'],   # int'e cast
                    "description": df.iloc[int(idx)]['description'][:300] + "...",
                    "image_url": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{df.iloc[int(idx)]['appid']}/header.jpg",
                    "link": f"https://store.steampowered.com/app/{df.iloc[int(idx)]['appid']}/"
                }
                recommendations.append(game)

    games = df['name'].tolist()
    return render_template('index.html', games=games, recommendations=recommendations)

if __name__ == "__main__":
    app.run(debug=True)
