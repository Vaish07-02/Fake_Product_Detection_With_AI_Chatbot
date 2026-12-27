import os
import re
import time
import logging
import joblib
import nltk
import numpy as np
from collections import Counter
from flask import Flask, request, jsonify
from flask_cors import CORS
from playwright.sync_api import sync_playwright
from nltk.sentiment import SentimentIntensityAnalyzer
from scipy.sparse import hstack, csr_matrix
from deep_translator import GoogleTranslator

# ------------------ SETUP ------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

nltk.download("vader_lexicon", quiet=True)
sia = SentimentIntensityAnalyzer()

# ------------------ LANGUAGE CODES ------------------
LANGUAGE_CODES = {
    "English": "en",
    "Hindi": "hi",
    "Bengali": "bn",
    "Telugu": "te",
    "Marathi": "mr",
    "Tamil": "ta",
    "Gujarati": "gu",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Punjabi": "pa",
    "English": "en"
}

# ------------------ LOAD ML MODELS ------------------
MODEL_DIR = "saved_models"
MODEL_FILE = f"{MODEL_DIR}/fake_review_model.pkl"
try:
    import warnings
    from sklearn.exceptions import InconsistentVersionWarning
    warnings.simplefilter("error", InconsistentVersionWarning)
    model = joblib.load(MODEL_FILE)
except Exception:  # missing, or saved by another scikit-learn version
    import subprocess, sys
    logger.warning("Training the model, this takes a minute...")
    subprocess.run([sys.executable, "train_model.py"], check=True)
    model = joblib.load(MODEL_FILE)
logger.info("ML model loaded")

# ------------------ HELPERS ------------------
def extract_asin(url):
    match = re.search(r"/([A-Z0-9]{10})(?:[/?]|$)", url)
    return match.group(1) if match else None

def apply_stealth(page):
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        window.chrome = { runtime: {} };
        Object.defineProperty(navigator, 'languages', {get: () => ['en-IN', 'en']});
        Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3,4,5]});
    """)

def safe_text(el):
    try:
        return el.inner_text().strip()
    except:
        return None

def calculate_behavioral_features(review_text):
    words = review_text.split()
    word_count = len(words)
    char_count = len(review_text)
    exclamation_count = review_text.count('!')
    word_freq = Counter(words)
    max_word_repetition = max(word_freq.values()) if word_freq else 0
    generic_phrases = ['good', 'nice', 'awesome', 'great', 'excellent', 'best', 'worst', 'bad', 'amazing', 'love', 'perfect']
    generic_phrase_count = sum(1 for word in words if word.lower() in generic_phrases)
    caps_count = sum(1 for c in review_text if c.isupper())
    caps_ratio = caps_count / char_count if char_count > 0 else 0
    return {
        'word_count': int(word_count),
        'char_count': int(char_count),
        'exclamation_count': int(exclamation_count),
        'max_word_repetition': int(max_word_repetition),
        'generic_phrase_count': int(generic_phrase_count),
        'caps_ratio': round(float(caps_ratio), 3)
    }

def extract_features(review_text):
    X_text = tfidf.transform([review_text])
    sentiment = sia.polarity_scores(review_text)["compound"]
    review_length = len(review_text.split())
    numeric = np.array([[sentiment, 0, 0, 0, review_length, 1, 0]])
    X_num = scaler.transform(numeric)
    return hstack([X_text, csr_matrix(X_num)]), sentiment

# ------------------ IMPROVED PREDICTION ------------------
def predict_review(review_text, rating=None, verified=False):
    sentiment_score = sia.polarity_scores(review_text)["compound"]
    
    # Start with a neutral base instead of relying solely on ML model
    behavioral = calculate_behavioral_features(review_text)
    reasoning = []
    
    # Start with 50% base (neutral)
    base_fake_score = 50
    adjustment = 0

    # STRONG FAKE indicators (increase fake score significantly)
    if behavioral["word_count"] < 8:
        adjustment += 30
        reasoning.append(f"Extremely short review ({behavioral['word_count']} words) - typical of fake reviews")
    elif behavioral["word_count"] < 15:
        adjustment += 15
        reasoning.append(f"Very short review ({behavioral['word_count']} words) - lacks authenticity")
    
    if behavioral["exclamation_count"] > 3:
        adjustment += 20
        reasoning.append(f"Excessive exclamation marks ({behavioral['exclamation_count']}) - overly enthusiastic")
    
    if behavioral["caps_ratio"] > 0.25:
        adjustment += 25
        reasoning.append(f"High capitalization ratio ({(behavioral['caps_ratio']*100):.1f}%) - spam-like")
    
    if behavioral["max_word_repetition"] > 5:
        adjustment += 18
        reasoning.append(f"Unnatural word repetition ({behavioral['max_word_repetition']} times)")
    
    if behavioral["generic_phrase_count"] > 5:
        adjustment += 20
        reasoning.append(f"Too many generic phrases ({behavioral['generic_phrase_count']}) - template-like")
    elif behavioral["generic_phrase_count"] > 3:
        adjustment += 10
        reasoning.append(f"Multiple generic phrases ({behavioral['generic_phrase_count']})")
    
    # Extreme sentiment is suspicious
    if abs(sentiment_score) > 0.85:
        adjustment += 18
        reasoning.append(f"Extreme sentiment score ({sentiment_score:.2f}) - possibly exaggerated")
    elif abs(sentiment_score) > 0.7:
        adjustment += 10
        reasoning.append(f"High sentiment score ({sentiment_score:.2f})")
    
    # Not verified purchase is a major red flag
    if not verified:
        adjustment += 25
        reasoning.append("NOT a verified purchase - major credibility issue")
    
    # Rating patterns
    if rating:
        if rating == 5.0 and behavioral["word_count"] < 20:
            adjustment += 20
            reasoning.append("Perfect 5⭐ rating with minimal content - highly suspicious")
        elif rating == 1.0 and behavioral["word_count"] < 20:
            adjustment += 20
            reasoning.append("Lowest 1⭐ rating with minimal content - possibly competitor attack")
        elif rating in [1.0, 5.0] and behavioral["word_count"] < 30:
            adjustment += 10
            reasoning.append(f"Extreme rating ({rating}⭐) with limited detail")
    
    # REAL indicators (decrease fake score)
    if behavioral["word_count"] > 80:
        adjustment -= 25
        reasoning.append(f"Very detailed review ({behavioral['word_count']} words) - shows genuine experience")
    elif behavioral["word_count"] > 40:
        adjustment -= 15
        reasoning.append(f"Detailed review ({behavioral['word_count']} words)")
    
    if verified:
        adjustment -= 25
        reasoning.append("Verified purchase - significantly increases credibility")
    
    if 0.1 < abs(sentiment_score) < 0.6:
        adjustment -= 15
        reasoning.append("Balanced sentiment - natural expression")
    
    if rating and rating in [2.0, 3.0, 4.0]:
        adjustment -= 15
        reasoning.append(f"Moderate rating ({rating}⭐) - shows critical thinking")
    
    if behavioral["generic_phrase_count"] == 0 and behavioral["word_count"] > 20:
        adjustment -= 10
        reasoning.append("No generic phrases - original and specific content")
    
    if behavioral["exclamation_count"] == 0 and behavioral["word_count"] > 15:
        adjustment -= 8
        reasoning.append("Calm tone without exclamations - mature writing")

    # Calculate final scores
    final_fake = model.predict_proba([review_text])[0][1] * 100
    reasoning.insert(0, f"ML model: {final_fake:.0f}% likely computer-generated (fake)")
    final_real = 100 - final_fake

    # Determine prediction with better thresholds
    if final_fake >= 70:
        prediction = "Fake"
    elif final_fake >= 40:
        prediction = "Suspicious"
    else:
        prediction = "Real"

    rating_pattern = "Normal"
    if rating in [1.0, 5.0] and behavioral["word_count"] < 15:
        rating_pattern = "Suspicious"

    # Add default reasoning if empty
    if not reasoning:
        reasoning.append("Moderate indicators - no strong patterns detected")

    return {
        "prediction": prediction,
        "confidence_fake": round(float(final_fake), 2),
        "confidence_real": round(float(final_real), 2),
        "sentiment": (
            "Positive" if sentiment_score > 0.05 else
            "Negative" if sentiment_score < -0.05 else
            "Neutral"
        ),
        "sentiment_score": round(float(abs(sentiment_score)) * 100, 2),
        "behavioral_features": behavioral,
        "analysis": {
            "reasoning": reasoning,
            "base_probability": int(base_fake_score),
            "adjustments": int(adjustment),
            "behavioral_score": round(float(final_fake), 1)
        },
        "rating_pattern": rating_pattern
    }

# ------------------ SCRAPER ------------------
def scrape_stealthy(url, max_reviews=50):
    asin = extract_asin(url)
    if not asin:
        return {"error": "Invalid Amazon URL / ASIN not found"}
    
    reviews = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=os.getenv("HEADLESS") == "1", args=["--disable-blink-features=AutomationControlled", "--no-sandbox", "--disable-dev-shm-usage"])
        context = browser.new_context(
            storage_state="amazon_cookies.json" if os.path.exists("amazon_cookies.json") else None,
            locale="en-IN")
        page = context.new_page()
        apply_stealth(page)

        try:
            host = re.search(r"amazon\.[a-z.]+", url)
            base = f"https://www.{host.group(0) if host else 'amazon.in'}"
            review_url = f"{base}/product-reviews/{asin}?sortBy=recent"
            logger.info(f"Opening: {review_url}")
            page.goto(review_url, wait_until="domcontentloaded", timeout=60000)
            if "/ap/signin" in page.url:
                # Not logged in: the product page still shows a few top reviews
                logger.info("Sign-in required, using product page")
                page.goto(f"{base}/dp/{asin}", wait_until="domcontentloaded", timeout=60000)
            if page.query_selector('form[action*="validateCaptcha"]'):
                return {"error": "Amazon showed a robot check. Run amazon_login.py again, then retry."}

            box = '[data-hook="review"], div[id^="customer_review"]'
            def has_reviews():
                for _ in range(6):   # scroll: reviews can load lazily
                    if page.query_selector(box):
                        return True
                    page.mouse.wheel(0, 3000)
                    time.sleep(1.5)
                return False

            if not has_reviews() and "/dp/" not in page.url:
                logger.info("No reviews on review page, trying product page")
                page.goto(f"{base}/dp/{asin}", wait_until="domcontentloaded", timeout=60000)
                has_reviews()

            while len(reviews) < max_reviews:
                page.wait_for_selector(box, timeout=20000, state="attached")

                seen = {r["review"] for r in reviews}
                for el in page.query_selector_all(box):
                    if len(reviews) >= max_reviews:
                        break
                    
                    body_el = el.query_selector('[data-hook="review-body"], [data-hook="reviewRichContentContainer"], .review-text')
                    review_text = safe_text(body_el)
                    if not review_text or len(review_text) < 5 or review_text[:500] in seen:
                        continue

                    # FIXED: Better author extraction
                    author_el = el.query_selector('[data-hook="review-author"]')
                    if author_el:
                        author_text = safe_text(author_el)
                        # Extract name after "Reviewed in"
                        if author_text:
                            author = author_text.split('\n')[0].strip()
                        else:
                            author = "Anonymous"
                    else:
                        author_el2 = el.query_selector('.a-profile-name')
                        author = safe_text(author_el2) if author_el2 else "Anonymous"
                    
                    rating_el = el.query_selector('[data-hook="review-star-rating"]')
                    rating = None
                    if rating_el:
                        try:
                            rating_text = safe_text(rating_el)
                            if rating_text:
                                rating = float(rating_text.split()[0])
                        except:
                            rating = None
                    
                    verified = bool(el.query_selector('[data-hook="avp-badge"]'))
                    
                    date_el = el.query_selector('[data-hook="review-date"]')
                    review_date, country = "N/A", "N/A"
                    if date_el:
                        date_text = safe_text(date_el)
                        if date_text:
                            parts = date_text.split(" on ")
                            if len(parts) == 2:
                                country = parts[0].replace("Reviewed in ", "")
                                review_date = parts[1]
                    
                    helpful_count = 0
                    helpful_el = el.query_selector('[data-hook="helpful-vote-statement"]')
                    if helpful_el:
                        helpful_text = safe_text(helpful_el)
                        if helpful_text:
                            match = re.search(r'(\d+)', helpful_text)
                            if match:
                                helpful_count = int(match.group(1))

                    ml = predict_review(review_text, rating, verified)

                    reviews.append({
                        "review": review_text[:500],
                        "author": str(author),
                        "rating": float(rating) if rating else None,
                        "verified_purchase": bool(verified),
                        "review_date": str(review_date),
                        "country": str(country),
                        "helpful_count": int(helpful_count),
                        **ml
                    })

                next_btn = page.query_selector("li.a-last a")
                if next_btn:
                    next_btn.click()
                    time.sleep(3)
                else:
                    break

            return reviews

        except Exception as e:
            logger.error(e)
            if reviews:
                return reviews
            try:   # keep a picture of what Amazon showed, to diagnose
                logger.error(f"Failed on {page.url} - title: {page.title()}")
                page.screenshot(path="amazon_debug.png")
            except Exception:
                pass
            return {"error": "No reviews could be read. Run amazon_login.py to refresh the login, then retry."}
        finally:
            context.close()
            browser.close()

# ------------------ API ------------------
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    url = data.get("url")
    max_reviews = data.get("max_reviews", 50)
    try:
        reviews = scrape_stealthy(url, max_reviews)
    except Exception as e:
        logger.exception("Scraper failed")
        return jsonify({"error": f"Scraper failed: {str(e).splitlines()[0] if str(e) else type(e).__name__}"}), 500

    if isinstance(reviews, dict):
        return jsonify(reviews), 500

    total = len(reviews)
    fake_count = sum(1 for r in reviews if r["prediction"] == "Fake")
    genuine_count = sum(1 for r in reviews if r["prediction"] == "Real")
    uncertain_count = sum(1 for r in reviews if r["prediction"] == "Suspicious")

    # Calculate average confidence percentages
    avg_fake_percent = round(float(sum(r["confidence_fake"] for r in reviews) / total), 1) if total else 0
    avg_genuine_percent = round(float(sum(r["confidence_real"] for r in reviews) / total), 1) if total else 0
    
    burst_details = [{"date": str(date), "count": int(count)} for date, count in Counter([r['review_date'] for r in reviews]).items() if count >= 3 and date != "N/A"]

    summary = {
        "total_reviews": int(total),
        "fake_count": int(fake_count),
        "uncertain_count": int(uncertain_count),
        "genuine_count": int(genuine_count),
        "fake_percent": float(avg_fake_percent),
        "uncertain_percent": round(float(uncertain_count / total * 100), 1) if total else 0,
        "genuine_percent": float(avg_genuine_percent),
        "verified_percent": round(float(sum(1 for r in reviews if r["verified_purchase"]) / total * 100), 1) if total else 0,
        "rating_distribution": {str(k): int(v) for k, v in Counter(r["rating"] for r in reviews if r["rating"]).items()},
        "sentiment_distribution": {str(k): int(v) for k, v in Counter(r["sentiment"] for r in reviews).items()},
        "bursts_detected": bool(len(burst_details) > 0),
        "burst_details": burst_details
    }

    return jsonify({"reviews": reviews, "summary": summary})

@app.route("/translate", methods=["POST"])
def translate():
    data = request.get_json()
    text = data.get("text")
    target_language = data.get("target_language", "Hindi")
    
    try:
        target_code = LANGUAGE_CODES.get(target_language, "hi")
        if len(text) > 4500:
            text = text[:4500] + "..."
        translated_text = GoogleTranslator(source='auto', target=target_code).translate(text)
        return jsonify({"translated_text": translated_text, "target_language": target_language})
    except Exception as e:
        logger.error(f"Translation error: {e}")
        return jsonify({"error": str(e), "translated_text": text})

if __name__ == "__main__":
    app.run(port=8000, debug=True)