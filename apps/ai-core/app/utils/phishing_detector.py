import os
import re
from typing import Dict

# Global model variable
model = None
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model_weights', 'phish_bert_model.joblib')

def load_model():
    global model
    if model is not None:
        return model
    
    try:
        import joblib
        model = joblib.load(MODEL_PATH)
        print(f"✅ Phishing model loaded from {MODEL_PATH}")
        return model
    except ImportError:
        print("⚠️ joblib not installed. Falling back to heuristics.")
        return None
    except Exception as e:
        print(f"⚠️ Failed to load phishing model: {e}. Falling back to heuristics.")
        return None

def preprocess_email(email: Dict) -> str:
    '''Preprocess email for model input (simple text extraction).'''
    body = email.get('body', '')
    subject = email.get('subject', '')
    sender = email.get('sender', '')
    
    # Basic cleaning
    text = f"Subject: {subject} From: {sender} Body: {body}"
    text = re.sub(r'\s+', ' ', text).strip().lower()
    return text

def is_phishing_ml(text: str) -> bool:
    '''Use ML model for phishing detection.'''
    model = load_model()
    if model is None:
        # Fallback to heuristic if model not loaded
        return is_phishing_heuristic(text)
    
    try:
        import joblib  # Ensure available for predict
        # Assume model takes preprocessed text and returns probability or label
        # Adjust based on your model's input/output (e.g., if it needs vectorization)
        prediction = model.predict([text])[0]
        probability = model.predict_proba([text])[0][1] if hasattr(model, 'predict_proba') else 0.5
        
        return prediction == 1 or probability > 0.5  # 1 = phishing
    except Exception as e:
        print(f"Model prediction error: {e}")
        return is_phishing_heuristic(text)

def is_phishing_heuristic(text: str) -> bool:
    '''Fallback heuristic detection.'''
    suspicious_keywords = [
        'urgent', 'account suspended', 'verify now', 'immediate action required',
        'click here', 'update your information', 'password reset', 'login now'
    ]
    
    if any(keyword in text for keyword in suspicious_keywords):
        return True
    
    suspicious_domains = ['.ru', '.cn', '.tk', '.xyz', '.top', '.ga', '.ml']
    if any(domain in text for domain in suspicious_domains):
        return True
    
    # Sender domain check (basic)
    if 'from:' in text and not re.search(r'from:.*@(gmail\.com|outlook\.com|yahoo\.com|company\.com)', text):
        return True
    
    return False

def analyze_email(email: Dict) -> Dict:
    '''Analyze email using ML model for phishing risk.'''
    body = email.get('body', '')
    sender = email.get('sender', '')
    subject = email.get('subject', '')
    
    preprocessed = preprocess_email(email)
    is_phish = is_phishing_ml(preprocessed)
    
    risk_level = 'high' if is_phish else 'low'
    confidence = 'high' if risk_level == 'low' else 'medium'  # Adjust based on model
    
    summary = f"Risk level: {risk_level} (phishing: {is_phish}). Subject: {subject[:50]}... Sender: {sender}"
    
    return {
        'risk_level': risk_level,
        'confidence': confidence,
        'summary': summary,
        'is_phishing': is_phish,
        'recommendation': 'safe_to_reply' if risk_level == 'low' else 'review_manually'
    }