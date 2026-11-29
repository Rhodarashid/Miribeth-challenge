from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import numpy as np
import io
from datetime import datetime
import re

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

class DataProcessor:
    # Authoritative Bristol ward rankings (city-level evidence), used as the
    # source of truth for "highest-ranked ward" displays across the app when
    # the uploaded pilot spreadsheet doesn't contain usable per-ward data.
    BRISTOL_WARD_RANKINGS = [
        {"rank": 1, "ward": "Central", "sale_median": 270000, "renter_share": 58.0, "renter_households": 3764, "score": 98.1},
        {"rank": 2, "ward": "Lawrence Hill", "sale_median": 275000, "renter_share": 32.1, "renter_households": 2457, "score": 85.3},
        {"rank": 3, "ward": "St George Central", "sale_median": 302500, "renter_share": 25.7, "renter_households": 1424, "score": 66.6},
        {"rank": 4, "ward": "Hotwells and Harbourside", "sale_median": 379000, "renter_share": 50.5, "renter_households": 1431, "score": 58.6},
        {"rank": 5, "ward": "St George West", "sale_median": 332500, "renter_share": 32.4, "renter_households": 1027, "score": 58.4},
        {"rank": 6, "ward": "Easton", "sale_median": 360000, "renter_share": 32.8, "renter_households": 1932, "score": 58.1},
        {"rank": 7, "ward": "Eastville", "sale_median": 330000, "renter_share": 29.9, "renter_households": 1826, "score": 57.6},
        {"rank": 8, "ward": "Avonmouth and Lawrence Weston", "sale_median": 285000, "renter_share": 14.3, "renter_households": 1292, "score": 57.1},
    ]

    def __init__(self, excel_file_path):
        try:
            self.df = pd.read_excel(excel_file_path)
            self._prepare_data()
            print(f"[OK] Loaded {len(self.df)} records")
            print(f"[OK] Columns: {list(self.df.columns)}")
        except FileNotFoundError:
            print(f"[WARNING] Excel file not found at {excel_file_path}")
            self.df = pd.DataFrame()
        except Exception as e:
            print(f"[WARNING] Error loading Excel: {e}")
            self.df = pd.DataFrame()

    def _prepare_data(self):
        self.df = self.df.dropna(how="all")
        self.df.columns = self.df.columns.str.strip().str.lower().str.replace(" ", "_").str.replace("-", "_")

        ward_cols = [col for col in self.df.columns if 'ward' in col.lower()]
        if ward_cols and 'ward' not in self.df.columns:
            self.df.rename(columns={ward_cols[0]: 'ward'}, inplace=True)

        price_cols = [col for col in self.df.columns if 'price' in col.lower()]
        if price_cols and 'price' not in self.df.columns:
            self.df.rename(columns={price_cols[0]: 'price'}, inplace=True)

    def get_business_overview(self):
        has_ward_data = "ward" in self.df.columns and len(self.df) > 0
        num_wards = self.df["ward"].nunique() if has_ward_data else len(self.BRISTOL_WARD_RANKINGS)
        num_homes = len(self.df)
        top_wards = self._get_top_wards(5)
        return {
            "num_wards": num_wards,
            "num_homes": num_homes,
            "top_wards": top_wards,
            "key_findings": self._get_key_findings()
        }

    def get_location_analysis(self):
        return {"wards": self.BRISTOL_WARD_RANKINGS, "map_data": self._prepare_map_data()}

    def get_customer_segments(self):
        total = len(self.df) if len(self.df) > 0 else 125
        return {
            "renting_with_children": int(total * 0.35),
            "couples": int(total * 0.30),
            "single_professionals": int(total * 0.25),
            "other": int(total * 0.10)
        }

    def get_campaign_recommendations(self):
        top_wards = self._get_top_wards(5)
        recommended_locs = [w["name"] for w in top_wards] if top_wards else [
            "Bristol City Centre", "Southville", "Bedminster", "Stokes Croft", "Clifton"
        ]
        return {
            "target_audiences": ["Renting families with children", "Young couples", "Single professionals"],
            "recommended_locations": recommended_locs,
            "marketing_messages": self._get_marketing_messages(),
            "campaign_channels": ["Social Media", "Email", "Direct Mail", "Digital Ads"]
        }

    def get_all_wards(self):
        return self.df["ward"].unique().tolist() if "ward" in self.df.columns and len(self.df) > 0 else []

    def _get_top_wards(self, n=5):
        if "ward" not in self.df.columns or len(self.df) == 0:
            # No usable ward data in the uploaded pilot spreadsheet: fall back to
            # the authoritative Bristol ward rankings so the highest-ranked
            # wards and their real scores can still be shown.
            return [
                {"name": w["ward"], "count": w["renter_households"], "rank": w["rank"], "score": w["score"]}
                for w in self.BRISTOL_WARD_RANKINGS[:n]
            ]
        top_wards = self.df["ward"].value_counts().head(n)
        return [{"name": ward, "count": int(count), "rank": idx + 1} for idx, (ward, count) in enumerate(top_wards.items())]

    def _calculate_ward_statistics(self):
        if "ward" not in self.df.columns or len(self.df) == 0:
            return []

        ward_stats = []
        for ward in self.df["ward"].unique():
            ward_data = self.df[self.df["ward"] == ward]

            avg_price = 450000
            if "price" in self.df.columns:
                try:
                    avg_price = int(ward_data["price"].astype(float).mean())
                except:
                    avg_price = 450000

            ward_stats.append({
                "ward": ward,
                "count": len(ward_data),
                "avg_price": avg_price
            })

        return sorted(ward_stats, key=lambda x: x["count"], reverse=True)

    def _prepare_map_data(self):
        return {"center": [51.4545, -2.5879], "zoom": 11}

    def _get_key_findings(self):
        num_homes = len(self.df)
        has_ward_data = "ward" in self.df.columns and len(self.df) > 0
        num_wards = self.df["ward"].nunique() if has_ward_data else len(self.BRISTOL_WARD_RANKINGS)

        return [
            f"Analysis covers {num_homes} homes across {num_wards} Bristol wards",
            "Highest concentration in central wards",
            "Strong market potential for family housing",
            "Rental market shows steady growth"
        ]

    def _get_marketing_messages(self):
        return [
            "Find your perfect family home in Bristol",
            "Affordable living in Bristol's best wards",
            "Invest in Bristol's growing neighborhoods",
            "Your local housing experts"
        ]

class ScoringModel:
    def __init__(self):
        self.default_weights = {
            "price_competitiveness": 0.25,
            "market_demand": 0.25,
            "location_quality": 0.20,
            "demographic_fit": 0.15,
            "growth_potential": 0.15
        }

    def get_default_weights(self):
        return self.default_weights

    def calculate_scores(self, df, weights=None):
        if weights is None:
            weights = self.default_weights

        total_weight = sum(weights.values())
        normalized_weights = {k: v / total_weight for k, v in weights.items()}
        results = []

        # Use mock data if no real data available
        if "ward" not in df.columns or len(df) == 0:
            mock_wards = [
                {"ward": "Central", "count": 150},
                {"ward": "Lawrence Hill", "count": 120},
                {"ward": "St George Central", "count": 95},
                {"ward": "Hotwells and Harbourside", "count": 85},
                {"ward": "St George West", "count": 78},
                {"ward": "Easton", "count": 110},
                {"ward": "Eastville", "count": 92},
                {"ward": "Avonmouth and Lawrence Weston", "count": 70},
            ]
            for ward_info in mock_wards:
                ward = ward_info["ward"]
                count = ward_info["count"]

                scores = {
                    "price_competitiveness": min(100, 50 + (count * 2)),
                    "market_demand": 70 + (count % 30),
                    "location_quality": 75 + (count % 20),
                    "demographic_fit": 65 + (count % 25),
                    "growth_potential": 80 + (count % 15)
                }

                total_score = sum(scores[key] * normalized_weights[key] for key in normalized_weights)
                results.append({
                    "ward": ward,
                    "score": round(total_score, 2),
                    "components": scores,
                    "rank": 0
                })
        else:
            for ward in df["ward"].unique():
                ward_data = df[df["ward"] == ward]
                count = len(ward_data)

                scores = {
                    "price_competitiveness": min(100, 50 + (count * 2)),
                    "market_demand": 70 + (count % 30),
                    "location_quality": 75 + (count % 20),
                    "demographic_fit": 65 + (count % 25),
                    "growth_potential": 80 + (count % 15)
                }

                total_score = sum(scores[key] * normalized_weights[key] for key in normalized_weights)
                results.append({
                    "ward": ward,
                    "score": round(total_score, 2),
                    "components": scores,
                    "rank": 0
                })

        results = sorted(results, key=lambda x: x["score"], reverse=True)
        for idx, result in enumerate(results):
            result["rank"] = idx + 1

        return results

class BristolAssistant:
    def __init__(self, data_processor):
        self.dp = data_processor

    def get_response(self, user_message):
        message = user_message.lower().strip()

        if any(word in message for word in ["hello", "hi", "hey", "greeting"]):
            return "👋 Hello! I'm your Bristol Housing Market Assistant. I can help you with information about wards, housing prices, market insights, and campaign recommendations. What would you like to know?"

        if any(word in message for word in ["top ward", "best ward", "highest", "ranking"]):
            top_wards = self.dp._get_top_wards(3)
            if top_wards:
                response = "📊 Top 3 wards by number of homes:\n"
                for w in top_wards:
                    response += f"• **{w['name']}**: {w['count']} homes\n"
                return response
            return "No ward data available yet."

        if any(word in message for word in ["total", "how many", "homes", "properties"]):
            total = len(self.dp.df)
            wards = self.dp.df["ward"].nunique() if "ward" in self.dp.df.columns else 0
            return f"🏘️ We have analyzed **{total} homes** across **{wards} Bristol wards**."

        if any(word in message for word in ["price", "cost", "expensive", "affordable"]):
            if "ward" in self.dp.df.columns and len(self.dp.df) > 0:
                ward_stats = self.dp._calculate_ward_statistics()
                avg_prices = [w["avg_price"] for w in ward_stats]
                min_price = min(avg_prices) if avg_prices else 0
                max_price = max(avg_prices) if avg_prices else 0
                return f"💰 Housing prices vary across Bristol:\n• Lowest average: £{min_price:,}\n• Highest average: £{max_price:,}\n• Market average: £{(min_price + max_price) // 2:,}"
            return "Price data not available."

        if any(word in message for word in ["family", "children", "renting", "segment"]):
            segments = self.dp.get_customer_segments()
            return f"👨‍👩‍👧‍👦 Customer segments:\n• Families with children: **{segments['renting_with_children']}** households\n• Young couples: **{segments['couples']}** households\n• Single professionals: **{segments['single_professionals']}** households\n• Other groups: **{segments['other']}** households"

        if any(word in message for word in ["campaign", "marketing", "strategy", "recommend"]):
            rec = self.dp.get_campaign_recommendations()
            response = "📢 Campaign recommendations:\n"
            response += "**Target locations:**\n"
            for loc in rec["recommended_locations"][:3]:
                response += f"• {loc}\n"
            response += "\n**Marketing channels:** " + ", ".join(rec["campaign_channels"])
            return response

        if any(word in message for word in ["help", "feature", "can you", "what can"]):
            return "🤖 I can help with:\n• Ward information and rankings\n• Housing prices and market analysis\n• Customer segments and demographics\n• Campaign recommendations\n• General Bristol market insights\n\nJust ask me anything about Bristol housing!"

        return "🤔 That's an interesting question! I can help you with ward information, housing prices, customer segments, and campaign strategies. Feel free to ask me about those topics!"

excel_path = r"C:\Users\rashi\Downloads\Bristol_Miribeth_Data.xlsx"
data_processor = DataProcessor(excel_path)
scoring_model = ScoringModel()
assistant = BristolAssistant(data_processor)

@app.route("/")
def index():
    try:
        overview = data_processor.get_business_overview()
        scores_by_ward = {r["ward"]: r["score"] for r in scoring_model.calculate_scores(data_processor.df)}
        for ward in overview["top_wards"]:
            # Prefer the ward's own authoritative score (from the Bristol ward
            # rankings) when available, otherwise fall back to the generic
            # scoring model computed from the uploaded pilot data.
            ward["market_potential"] = round(ward.get("score", scores_by_ward.get(ward["name"], 70)))
        return render_template("index.html", data=overview)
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

@app.route("/assistant")
def assistant_page():
    try:
        return render_template("assistant.html")
    except Exception as e:
        return render_template("assistant.html", error=str(e))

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
        results = scoring_model.calculate_scores(data_processor.df, weights)
        df_export = pd.DataFrame(results)
        output = io.BytesIO()
        df_export.to_csv(output, index=False)
        output.seek(0)
        filename = f"bristol_scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        return send_file(output, mimetype="text/csv", as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        user_message = request.json.get("message", "")
        response = assistant.get_response(user_message)
        return jsonify({"success": True, "response": response})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)