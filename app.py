from flask import Flask, render_template, request, jsonify
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

app = Flask(__name__)
app.secret_key = 'change_this_in_production'

# --- AI MODEL SETUP ---
vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
model = LogisticRegression()

def train_ai_model():
    print("Training AI Model...")
    data = {
        'text': [
            'I love you', 'You are amazing', 'Have a nice day', 'Great job', 'Awesome work',
            'Thank you so much', 'This is wonderful', 'You did a great job', 'Well done',
            'Beautiful day today', 'I really appreciate your help', 'You are so kind',
            'You are a stupid idiot', 'Go to hell', 'Worst person ever', 'I hate you',
            'Shut up you fool', 'You are worthless', 'Nobody likes you', 'Get lost loser',
            'You are disgusting', 'Kill yourself', 'You are trash', 'Horrible person'
        ],
        'label': [0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1]
    }
    df = pd.DataFrame(data)
    X = vectorizer.fit_transform(df['text'])
    y = df['label']
    model.fit(X, y)
    print("AI Model Trained Successfully!")

train_ai_model()

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/predict')
def predict_page():
    return render_template('predict.html')

# --- API ENDPOINTS ---
@app.route('/api/classify', methods=['POST'])
def classify():
    data = request.json or {}
    text = data.get('comment', '').strip()
    if not text:
        return jsonify({'error': 'No comment provided'}), 400
    
    x_new = vectorizer.transform([text])
    prediction = model.predict(x_new)[0]
    proba = model.predict_proba(x_new)[0]
    toxic_prob = round(proba[1] * 100, 1)
    
    return jsonify({
        'result': 'Toxic' if prediction == 1 else 'Non-Toxic',
        'toxic_percentage': toxic_prob,
        'safe_percentage': round(100 - toxic_prob, 1)
    })

if __name__ == '__main__':
    app.run(debug=True)