import os
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# -------------------------------
# 1. Seed URL (starting website)
# -------------------------------
SEED_URL = "https://whatsapp.com"

# -------------------------------
# 2. Queue and Visited
# -------------------------------
queue = []
visited = set()

queue.append(SEED_URL)

# -------------------------------
# 3. Create folder to save pages
# -------------------------------
os.makedirs("pages", exist_ok=True)

page_count = 0
MAX_PAGES = 5   # change to 10 if required

# -------------------------------
# 4. Crawler Loop
# -------------------------------
while queue and page_count < MAX_PAGES:

    # a. Remove first URL from queue
    current_url = queue.pop(0)

    # b. Skip if already visited
    if current_url in visited:
        continue

    print(f"Fetching: {current_url}")

    # c. Download webpage
    try:
        response = requests.get(current_url, timeout=5)
        if response.status_code != 200:
            continue
    except requests.exceptions.RequestException:
        continue

    # d. Save HTML content
    page_count += 1
    filename = f"pages/page_{page_count}.html"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(response.text)

    print(f"Saved: page_{page_count}.html")

    # e. Parse HTML and extract links
    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.find_all("a", href=True)
    print(f"Extracted {len(links)} links")

    for link in links:
        absolute_url = urljoin(current_url, link["href"])
        if absolute_url not in visited and absolute_url not in queue:
            queue.append(absolute_url)

    # f. Add URL to visited
    visited.add(current_url)

    # g. Politeness delay
    time.sleep(1)

# -------------------------------
# 5. Print Summary
# -------------------------------
print("\nCrawling Finished")
print("Total pages crawled:", page_count)
print("Total unique URLs visited:", len(visited))