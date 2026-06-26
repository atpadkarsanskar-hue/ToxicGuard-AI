from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)
app.secret_key = 'toxic_guard_secure_key'

# --- LIGHTWEIGHT CUSTOM AI CLASSIFIER ---
# ... बाकीचा खालील संपूर्ण कोड तसाच ठेवा जो आपण आधीच्या स्टेपमध्ये लिहिला होता ...
TOXIC_WORDS = [
    'stupid', 'idiot', 'hell', 'hate', 'shut up', 'fool', 'worthless', 
    'loser', 'disgusting', 'kill', 'trash', 'horrible', 'worst', 'ugly',
    'bastard', 'nonsense', 'mad', 'crazy', 'garbage', 'scam'
]

def analyze_toxicity(text):
    text_lower = text.lower()
    # केवळ अक्षरे आणि शब्द वेगळे करण्यासाठी regex
    words = re.findall(r'\b\w+選び\b|\b\w+\b', text_lower)
    
    if not words:
        return "Non-Toxic", 0.0
        
    toxic_count = 0
    for word in words:
        if word in TOXIC_WORDS:
            toxic_count += 1
            
    # टॉक्सिसिटी टक्केवारी कॅल्क्युलेट करणे
    match_ratio = (toxic_count / len(words)) * 100
    
    # जर एकही विषारी शब्द सापडला, तर किमान ६०% पेक्षा जास्त टॉक्सिसिटी दाखवणे
    if toxic_count > 0:
        toxic_prob = max(65.0, min(95.0, 60.0 + match_ratio))
    else:
        # जर वाक्य खूप चांगलं असेल तर थोडी सुरक्षित रँडम किंवा कमी व्हॅल्यू देणे
        toxic_prob = 5.0 if len(text_lower) > 5 else 0.0
        
    prediction = "Toxic" if toxic_prob >= 50 else "Non-Toxic"
    return prediction, round(toxic_prob, 1)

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

# --- API ENDPOINT ---
@app.route('/api/classify', methods=['POST'])
def classify():
    data = request.json or {}
    text = data.get('comment', '').strip()
    if not text:
        return jsonify({'error': 'No comment provided'}), 400
    
    result, toxic_prob = analyze_toxicity(text)
    
    return jsonify({
        'result': result,
        'toxic_percentage': toxic_prob,
        'safe_percentage': round(100 - toxic_prob, 1)
    })

if __name__ == '__main__':
    app.run(debug=True)
