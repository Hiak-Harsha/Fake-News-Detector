import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import PassiveAggressiveClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import joblib
import os
import re

# Offline stopwords list to avoid network hangs
stop_words = set(['i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've", "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should', "should've", 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't", 'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't", 'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"])

def clean_text(text):
    """Basic text cleaning function"""
    if not isinstance(text, str):
        return ""
    text = text.lower() # Lowercase
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE) # URL removal
    text = re.sub(r'\@\w+|\#','', text) # Mentions/Hashtags
    text = re.sub(r'[^\w\s]', '', text) # Punctuation removal
    
    # Remove stopwords
    words = text.split()
    words = [word for word in words if word not in stop_words]
    return ' '.join(words)

def generate_synthetic_data(n_samples=500):
    """Generates an offline synthetic dataset for initial testing to avoid network errors."""
    import random
    fake_patterns = [
        "shocking truth revealed about secret plot",
        "you won't believe what they don't want you to know",
        "miracle cure discovered by lonely housewife",
        "aliens confirmed by anonymous source inside area",
        "scandal destroys political career overnight guaranteed",
        "viral video exposes massive coverup in the government",
        "100% real no scam money making system free",
        "doctors hate him for this one simple trick",
        "classified documents prove the earth is completely hollow",
        "insider reveals global conspiracy to steal wealth"
    ]
    real_patterns = [
        "the local city council held a meeting to discuss budgets",
        "scientists publish new study on climate change effects",
        "the stock market closed slightly higher today after tech gains",
        "new infrastructure bill passes the senate with bipartisan support",
        "quarterly earnings report shows steady growth for the company",
        "weather service issues severe storm warning for the coastal region",
        "local community center opens new wing for youth programs",
        "researchers develop more efficient solar panel technology",
        "global sumit addresses international trade agreements",
        "medical journal publishes peer-reviewed research on vaccine efficacy"
    ]
    
    data = []
    for _ in range(n_samples):
        if random.random() > 0.5:
            text = random.choice(fake_patterns) + " " + random.choice(fake_patterns) + " " + str(random.randint(1, 1000))
            data.append({"text": text, "label": "FAKE"})
        else:
            text = random.choice(real_patterns) + " " + random.choice(real_patterns) + " " + str(random.randint(1, 1000))
            data.append({"text": text, "label": "REAL"})
            
    return pd.DataFrame(data)

def main():
    print("🚀 Starting Fake News Model Training Pipeline...")
    
    # 1. Load Data
    print("📥 Generating starter synthetic dataset for demonstration...")
    # NOTE: Replace 'generate_synthetic_data()' with your actual dataset!
    # Example: df = pd.read_csv("your_fake_news_dataset.csv")
    df = generate_synthetic_data(n_samples=1000)

    print(f"📊 Dataset Shape: {df.shape}")
    print("Label Distribution:")
    print(df['label'].value_counts())

    # 2. Preprocess Data
    print("🧹 Cleaning text data (this only takes a few seconds)...")
    df['content'] = df['text']
    df['clean_content'] = df['content'].apply(clean_text)

    # Split Data into Features (X) and Labels (y)
    X = df['clean_content']
    y = df['label']

    # Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 3. Vectorization (TF-IDF)
    print("🔢 Converting text to numerical features (TF-IDF)...")
    tfidf_vectorizer = TfidfVectorizer(max_df=0.7)
    tfidf_train = tfidf_vectorizer.fit_transform(X_train)
    tfidf_test = tfidf_vectorizer.transform(X_test)

    # 4. Model Training
    print("🧠 Training Passive-Aggressive Classifier...")
    pac = PassiveAggressiveClassifier(max_iter=50)
    pac.fit(tfidf_train, y_train)

    # 5. Evaluation
    print("📈 Evaluating Model...")
    y_pred = pac.predict(tfidf_test)
    score = accuracy_score(y_test, y_pred)
    print(f"✅ Accuracy: {round(score * 100, 2)}%")
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred, labels=['FAKE', 'REAL']))
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))

    # 6. Save Model & Vectorizer
    model_dir = "models"
    os.makedirs(model_dir, exist_ok=True)
    joblib.dump(pac, os.path.join(model_dir, 'fake_news_model.pkl'))
    joblib.dump(tfidf_vectorizer, os.path.join(model_dir, 'tfidf_vectorizer.pkl'))
    print(f"💾 Model and Vectorizer saved successfully in the '{model_dir}' directory.")
    print("🎉 Training Complete! You can now run `streamlit run app.py`.")

if __name__ == "__main__":
    main()
