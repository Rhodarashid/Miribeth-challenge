import os

BASE = r"C:\Users\rashi\.vscode\hack28_dash"
os.makedirs(f"{BASE}/templates", exist_ok=True)
os.makedirs(f"{BASE}/static/css", exist_ok=True)
os.makedirs(f"{BASE}/static/js", exist_ok=True)

files = {
    "requirements.txt": "Flask==2.3.0\npandas==2.0.0\nopenpyxl==3.10.0\nWerkzeug==2.3.0",
    "app.py": """from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
from data_processor import DataProcessor
from scoring_model import ScoringModel
import io
from datetime import datetime

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
data_processor = DataProcessor(r"C:\\Users\\rashi\\Downloads\\Bristol_Miribeth_Data.xlsx")
scoring_model = ScoringModel()

@app.route("/")
def index():
    try:
        return render_template("index.html", data=data_processor.get_business_overview())
    except Exception as e:
        return render_template("index.html", error=str(e))

@app.route("/location")
def location():
    try:
        return render_template("location.html", data=data_processor.get_location_analysis())
    except Exception as e:
        return render_template("location.html", error=str(e))

@app.route("/scoring")
def scoring():
    try:
        return render_template("scoring.html", wards=data_processor.get_all_wards(), weights=scoring_model.get_default_weights())
    except Exception as e:
        return render_template("scoring.html", error=str(e))

@app.route("/segmentation")
def segmentation():
    try:
        return render_template("segmentation.html", data=data_processor.get_customer_segments())
    except Exception as e:
        return render_template("segmentation.html", error=str(e))

@app.route("/campaigns")
def campaigns():
    try:
        return render_template("campaigns.html", data=data_processor.get_campaign_recommendations())
    except Exception as e:
        return render_template("campaigns.html", error=str(e))

@app.route("/api/calculate-scores", methods=["POST"])
def calculate_scores():
    try:
        weights = request.json.get("weights", {})
        return jsonify({"success": True, "data": scoring_model.calculate_scores(data_processor.df, weights)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/export-scores", methods=["POST"])
def export_scores():
    try:
        weights = request.json.get("weights", {})
        df = pd.DataFrame(scoring_model.calculate_scores(data_processor.df, weights))
        output = io.BytesIO()
        df.to_csv(output, index=False)
        output.seek(0)
        return send_file(output, mimetype="text/csv", as_attachment=True, download_name=f"bristol_scores_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv")
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
""",
}

for filename, content in files.items():
    path = os.path.join(BASE, filename)
    with open(path, "w") as f:
        f.write(content)
    print(f"✓ Created: {filename}")

print("\nSetup complete!")