from flask import Flask, render_template, request, redirect, url_for
import tensorflow as tf
from tensorflow.keras.preprocessing.sequence import pad_sequences
import pickle
import numpy as np
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import string

app = Flask(__name__)

# Initialize NLP components
nltk.download('stopwords')
nltk.download('wordnet')

class TextPreprocessor:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.punctuation = string.punctuation

    def preprocess(self, text):
        text = text.lower()
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        text = re.sub(r'<.*?>', '', text)
        text = text.translate(str.maketrans('', '', self.punctuation))
        text = ' '.join([word for word in text.split() if word not in self.stop_words])
        text = ' '.join([self.lemmatizer.lemmatize(word) for word in text.split()])
        return text

# Load model
try:
    model = tf.keras.models.load_model('model/sarcasm_modell.h5')
    with open('model/tokenizer.pkl', 'rb') as f:
        tokenizer = pickle.load(f)
    MAX_LENGTH = 100
    preprocessor = TextPreprocessor()
except Exception as e:
    print(f"Model loading error: {e}")
    model = None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['GET', 'POST'])
def predict_page():
    if request.method == 'POST':
        return redirect(url_for('process_prediction'))
    return render_template('predict.html')

@app.route('/process', methods=['POST'])
def process_prediction():
    if not model:
        return render_template('error.html', error="Model not loaded"), 500
        
    text = request.form.get('text', '').strip()
    if not text:
        return render_template('error.html', error="No text provided"), 400
    
    try:
        processed_text = preprocessor.preprocess(text)
        sequences = tokenizer.texts_to_sequences([processed_text])
        padded = pad_sequences(sequences, maxlen=MAX_LENGTH, padding='post')
        prediction = model.predict(padded)
        
        is_sarcastic = int(prediction[0][0] > 0.5)
        confidence = round(100 * (prediction[0][0] if is_sarcastic else 1 - prediction[0][0]), 2)
        
        return render_template('result.html',
                            sarcasm=is_sarcastic,
                            confidence=confidence,
                            text=text)
    except Exception as e:
        return render_template('error.html', error=str(e)), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)