from flask import Flask, render_template, request
from transformers import pipeline

app = Flask(__name__)

# Load HuggingFace sentiment model
sentiment_pipeline = pipeline("sentiment-analysis")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    review = request.form['review']

    # Handle empty / weird input
    if not review.strip():
        return render_template('index.html', prediction="Please enter valid text")

    try:
        result = sentiment_pipeline(review)[0]
        label = result['label']
        score = round(result['score'] * 100, 2)

        # Convert labels
        if label == "POSITIVE":
            sentiment = "Positive"
        else:
            sentiment = "Negative"

        output = f"{sentiment} ({score}%)"

    except:
        output = "Could not analyze"

    return render_template('index.html', prediction=output)

if __name__ == '__main__':
    app.run(debug=True)








# import pandas as pd
# import re
# import pickle

# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.svm import LinearSVC

# import nltk
# from nltk.corpus import stopwords
# from nltk.stem import WordNetLemmatizer

# # Initialize NLP tools
# lemmatizer = WordNetLemmatizer()
# stop_words = set(stopwords.words('english'))

# # 🔹 Text preprocessing function
# def preprocess(text):
#     text = text.lower()
#     text = re.sub(r'[^a-z\s]', '', text)

#     # 🔥 Handle negation patterns
#     text = text.replace("not good", "not_good")
#     text = text.replace("not happy", "not_happy")
#     text = text.replace("not bad", "not_bad")
#     text = text.replace("not satisfied", "not_satisfied")
#     text = text.replace("not worth", "not_worth")

#     words = text.split()

#     words = [
#         lemmatizer.lemmatize(word)
#         for word in words
#         if word not in stop_words
#     ]

#     return " ".join(words)

# # 🔹 Expanded dataset (add more if possible)
# data = {
#     'review': [
#         'I love this product',
#         'This is amazing',
#         'Very bad experience',
#         'Worst service ever',
#         'Not bad',
#         'Pretty good',
#         'I am very happy',
#         'This is terrible',
#         'Absolutely fantastic',
#         'I hate this',
#         'It is okay',
#         'Average product',

#         # 🔥 ADD THESE (IMPORTANT)
#         'I am not happy with this product',
#         'This is not good',
#         'Not satisfied with the service',
#         'I am not impressed',
#         'This product is not worth it',
#         'I am not happy',
#         'Not a good experience'
#     ],
#     'sentiment': [
#         'positive','positive','negative','negative','neutral',
#         'positive','positive','negative','positive','negative',
#         'neutral','neutral',

#         # 🔥 Labels
#         'negative','negative','negative','negative','negative','negative','negative'
#     ]
# }

# df = pd.DataFrame(data)

# # Apply NLP preprocessing
# df['review'] = df['review'].apply(preprocess)

# # TF-IDF (captures meaning better)
# vectorizer = TfidfVectorizer(
#     ngram_range=(1,2),
#     min_df=1
# )
# X = vectorizer.fit_transform(df['review'])

# # Model
# model = LinearSVC()
# model.fit(X, df['sentiment'])

# # Save everything
# pickle.dump(model, open('model.pkl', 'wb'))
# pickle.dump(vectorizer, open('vectorizer.pkl', 'wb'))

# print("✅ NLP Model trained and saved!")