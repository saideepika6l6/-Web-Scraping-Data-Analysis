from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import pandas as pd
import os
import json
from datetime import datetime

from scraper import scrape_website, save_to_csv, analyze_sentiment

app = Flask(__name__, static_folder="frontend")
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

OLD_FILE = os.path.join(DATA_DIR, "sentiment_results.csv")
METRICS_FILE = os.path.join(DATA_DIR, "scraper_metrics.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

DEFAULT_SETTINGS = {
    "website_url": "https://www.bbc.com/news",
    "scraping_interval": 10,
    "auto_scraping": False,
    "error_notifications": True
}


# CSV FILE MANAGEMENT
def get_csv_file():

    possible_files = [
        OLD_FILE,
        os.path.join(DATA_DIR, "sentiment_results.csv")
    ]

    for file_path in possible_files:
        if os.path.exists(file_path):
            return file_path

    return OLD_FILE


# SETTINGS MANAGEMENT
def get_settings():

    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                settings = json.load(file)

            return {**DEFAULT_SETTINGS, **settings}

        except Exception:
            pass

    return DEFAULT_SETTINGS.copy()


def save_settings(settings):

    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


# METRICS MANAGEMENT
def get_metrics():

    if os.path.exists(METRICS_FILE):
        try:
            with open(METRICS_FILE, "r", encoding="utf-8") as file:
                metrics = json.load(file)

            return {
                "last_run": metrics.get("last_run"),
                "total_runs": metrics.get("total_runs", 0),
                "successful_runs": metrics.get("successful_runs", 0),
                "error_alerts": metrics.get("error_alerts", 0)
            }

        except Exception:
            pass

    return {
        "last_run": None,
        "total_runs": 0,
        "successful_runs": 0,
        "error_alerts": 0
    }


def save_metrics(metrics):

    with open(METRICS_FILE, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)


# HOME PAGE
@app.route("/")
def home():

    return send_from_directory(app.static_folder, "index.html")


# FRONTEND FILES
@app.route("/<path:filename>")
def frontend_files(filename):

    return send_from_directory(app.static_folder, filename)


# DATA FILES
@app.route("/data/<path:filename>")
def data_files(filename):

    return send_from_directory(DATA_DIR, filename)


# SENTIMENT SUMMARY
@app.route("/api/sentiment")
def sentiment_summary():

    csv_file = get_csv_file()

    if not os.path.exists(csv_file):
        return jsonify({
            "total_articles": 0,
            "positive": 0,
            "negative": 0,
            "neutral": 0
        })

    try:
        df = pd.read_csv(csv_file)

        if "Sentiment" not in df.columns:
            return jsonify({"message": "Sentiment column not found"}), 500

        counts = df["Sentiment"].astype(str).str.strip().str.capitalize().value_counts()

        return jsonify({
            "total_articles": int(len(df)),
            "positive": int(counts.get("Positive", 0)),
            "negative": int(counts.get("Negative", 0)),
            "neutral": int(counts.get("Neutral", 0))
        })

    except Exception as e:
        app.logger.exception("Sentiment summary failed")
        return jsonify({"message": str(e)}), 500


# NEWS RESULTS
@app.route("/api/news")
def get_news():

    csv_file = get_csv_file()

    if not os.path.exists(csv_file):
        return jsonify([])

    try:
        df = pd.read_csv(csv_file)
        df = df.fillna("")

        return jsonify(df.to_dict(orient="records"))

    except Exception as e:
        app.logger.exception("News loading failed")
        return jsonify({"message": str(e)}), 500


# MONITORING
@app.route("/api/metrics")
def scraper_metrics():

    metrics = get_metrics()

    total = metrics["total_runs"]
    successful = metrics["successful_runs"]

    yield_rate = (
        round((successful / total) * 100, 2)
        if total > 0 else 0
    )

    return jsonify({
        "last_run": metrics["last_run"] or "Not yet run",
        "total_runs": total,
        "successful_runs": successful,
        "yield_rate": yield_rate,
        "error_alerts": metrics["error_alerts"],
        "active": True
    })


# GET SETTINGS
@app.route("/api/settings", methods=["GET"])
def get_settings_api():

    return jsonify(get_settings())


# UPDATE SETTINGS
@app.route("/api/settings", methods=["POST"])
def update_settings():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"message": "Invalid settings data"}), 400

    settings = get_settings()

    if "website_url" in data:

        url = str(data["website_url"]).strip()

        if not url.startswith(("http://", "https://")):
            return jsonify({"message": "Invalid website URL"}), 400

        settings["website_url"] = url

    if "scraping_interval" in data:

        try:
            interval = int(data["scraping_interval"])
        except (ValueError, TypeError):
            return jsonify({"message": "Invalid scraping interval"}), 400

        if interval not in [5, 10, 30, 60]:
            return jsonify({
                "message": "Choose 5, 10, 30 or 60 minutes"
            }), 400

        settings["scraping_interval"] = interval

    if "auto_scraping" in data:

        if not isinstance(data["auto_scraping"], bool):
            return jsonify({"message": "Invalid auto scraping value"}), 400

        settings["auto_scraping"] = data["auto_scraping"]

    if "error_notifications" in data:

        if not isinstance(data["error_notifications"], bool):
            return jsonify({"message": "Invalid notification value"}), 400

        settings["error_notifications"] = data["error_notifications"]

    save_settings(settings)

    return jsonify({
        "message": "Settings saved successfully!",
        "settings": settings
    })


# WEBSITE SCRAPING
@app.route("/api/scrape", methods=["POST"])
def scrape():

    data = request.get_json(silent=True) or {}

    url = str(data.get("url") or get_settings()["website_url"]).strip()

    if not url.startswith(("http://", "https://")):
        return jsonify({"message": "Please enter a valid website URL"}), 400

    metrics = get_metrics()

    metrics["total_runs"] += 1
    metrics["last_run"] = datetime.now().astimezone().isoformat()

    try:

        articles = scrape_website(url)

        if not isinstance(articles, dict):
            raise ValueError("Invalid scraping result")

        paragraphs = articles.get("paragraphs", [])

        if not paragraphs:
            raise ValueError("No paragraphs found. Please try another website URL.")

        save_to_csv(articles)

        sentiments = [
            analyze_sentiment(str(paragraph))
            for paragraph in paragraphs
        ]

        metrics["successful_runs"] += 1
        save_metrics(metrics)

        return jsonify({
            "message": "Scraping completed successfully!",
            "data": articles,
            "sentiment": {
                "total_articles": len(sentiments),
                "positive": sentiments.count("Positive"),
                "negative": sentiments.count("Negative"),
                "neutral": sentiments.count("Neutral")
            }
        })

    except Exception as e:

        metrics["error_alerts"] += 1
        save_metrics(metrics)

        app.logger.exception("Scraping failed")

        return jsonify({
            "message": str(e)
        }), 500


# RUN APPLICATION
if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )