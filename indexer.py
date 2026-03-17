import os
import json
import math
import string
from bs4 import BeautifulSoup
from collections import defaultdict

# ----------------------------------------
# Configuration
# ----------------------------------------

PAGES_FOLDER = "pages"

# ----------------------------------------
# Step 1 – Extract Visible Text
# ----------------------------------------

def extract_text(html):
    soup = BeautifulSoup(html, "html.parser")

    # Remove script and style elements
    for tag in soup(["script", "style"]):
        tag.decompose()

    text = soup.get_text(separator=" ")
    return text


# ----------------------------------------
# Step 2 – Tokenization & Cleaning
# ----------------------------------------

def tokenize(text):
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    words = text.split()
    return words


# ----------------------------------------
# Step 3 – Main Indexing Logic
# ----------------------------------------

def build_index():

    documents = {}
    term_frequencies = {}
    inverted_index = defaultdict(list)
    idf = {}

    # ------------------------------
    # Load HTML Files
    # ------------------------------
    for filename in os.listdir(PAGES_FOLDER):
        if filename.endswith(".html"):
            path = os.path.join(PAGES_FOLDER, filename)

            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                documents[filename] = f.read()

    total_docs = len(documents)
    print("Total Documents Indexed:", total_docs)

    # ------------------------------
    # Compute Term Frequency (TF)
    # ------------------------------
    for doc_id, html in documents.items():
        text = extract_text(html)
        words = tokenize(text)

        tf = defaultdict(int)

        for word in words:
            tf[word] += 1

        term_frequencies[doc_id] = dict(tf)

    # ------------------------------
    # Build Inverted Index
    # word → [(doc_id, frequency)]
    # ------------------------------
    for doc_id, tf_dict in term_frequencies.items():
        for word, freq in tf_dict.items():
            inverted_index[word].append((doc_id, freq))

    # ------------------------------
    # Compute IDF
    # IDF = log(Total_Documents / Documents_Containing_Word)
    # ------------------------------
    for word, doc_list in inverted_index.items():
        doc_count = len(doc_list)
        idf[word] = math.log(total_docs / doc_count)

    # ------------------------------
    # Save Inverted Index
    # ------------------------------
    with open("inverted_index.json", "w") as f:
        json.dump(inverted_index, f, indent=4)

    # ------------------------------
    # Save IDF
    # ------------------------------
    with open("idf.json", "w") as f:
        json.dump(idf, f, indent=4)

    # ------------------------------
    # Validation Output
    # ------------------------------
    print("Unique Terms:", len(inverted_index))

    print("\nSample Inverted Index Entries:")
    for word in list(inverted_index.keys())[:5]:
        print(word, "→", inverted_index[word])

    print("\nSample IDF Values:")
    for word in list(idf.keys())[:5]:
        print(word, "→", round(idf[word], 4))

    print("\n✅ Milestone 3 Completed Successfully!")


# ----------------------------------------
# Run Program
# ----------------------------------------

if __name__ == "__main__":
    build_index()