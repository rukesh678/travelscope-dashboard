import requests
from bs4 import BeautifulSoup
import pandas as pd

url = "https://en.wikipedia.org/wiki/World_Tourism_rankings"

headers = {"User-Agent": "Mozilla/5.0"}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

# Find correct table
tables = soup.find_all("table", class_="wikitable")
table = tables[0]   # First tourism table

rows = table.find_all("tr")[1:]

data = []

for row in rows:
    cols = row.find_all("td")

    if len(cols) >= 3:
        country = cols[0].text.strip()      # FIXED index
        visitors = cols[1].text.strip()     # FIXED index

        data.append({
            "Country": country,
            "Visitors (Millions)": visitors
        })

df = pd.DataFrame(data)

df.to_csv("tourism.csv", index=False)

print("Tourism data scraped successfully.")

