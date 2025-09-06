import pandas as pd
import requests
import time

csv_path = r"C:\Users\mumi5\OneDrive\Masaüstü\my_game_recommender\steam_games.csv"
df = pd.read_csv(csv_path)
df['description'] = ""

for i, appid in enumerate(df['appid']):
    try:
        response = requests.get(f"https://store.steampowered.com/api/appdetails?appids={appid}")
        data = response.json()

        # app_data None ise atla
        if not data or str(appid) not in data or not isinstance(data[str(appid)], dict):
            df.at[i, 'description'] = ""
            print(f"Hata: {i} - app_data boş")
            continue

        app_data = data[str(appid)]
        if not app_data.get('success') or 'data' not in app_data or not app_data['data']:
            df.at[i, 'description'] = ""
            print(f"Hata: {i} - success False veya data yok")
            continue

        description = app_data['data'].get('short_description', '')
        df.at[i, 'description'] = description

        time.sleep(1)  # API’yi yormamak için
    except Exception as e:
        print(f"Hata: {i} - {e}")
        df.at[i, 'description'] = ""

df.to_csv(r"C:\Users\mumi5\OneDrive\Masaüstü\my_game_recommender\steam_games_with_desc.csv", index=False)
print("Tamamlandı! Yeni CSV kaydedildi.")
