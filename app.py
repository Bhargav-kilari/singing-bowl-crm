# =============================================================================
# app.py — Singing Bowl Outreach CRM
# Clean Flask application — all routes functional, no dead ends
# =============================================================================

import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from database      import init_db, get_all_leads, add_lead, delete_lead, get_lead_by_id, get_stats
from buyer_search  import search_buyers, lookup_buyer
from email_generator import generate_email, detect_niche
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "singing-bowl-crm-secret-2024")

# Read optional config from .env
SERPAPI_KEY  = os.environ.get("SERPAPI_KEY",  "")
SENDER_NAME  = os.environ.get("SENDER_NAME",  "The Singing Bowl Co. Team")

init_db()


# =============================================================================
# HOME — Dashboard
# =============================================================================
@app.route("/")
def index():
    leads = get_all_leads()
    stats = get_stats()
    return render_template("index.html", leads=leads, stats=stats)


# =============================================================================
# ADD LEAD
# =============================================================================
@app.route("/add_lead", methods=["POST"])
def add_lead_route():
    company  = request.form.get("company",  "").strip()
    email    = request.form.get("email",    "").strip()
    platform = request.form.get("platform", "Other").strip()
    status   = request.form.get("status",   "New").strip()
    website  = request.form.get("website",  "").strip()

    if not company or not email:
        return jsonify({"success": False, "message": "Company name and email are required."}), 400

    # Basic email format check
    import re
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return jsonify({"success": False, "message": "Invalid email address format."}), 400

    add_lead(company, email, platform, status, website)
    return jsonify({"success": True, "message": f"Lead '{company}' added successfully!"})


# =============================================================================
# DELETE LEAD
# =============================================================================
@app.route("/delete_lead/<int:lead_id>", methods=["POST"])
def delete_lead_route(lead_id):
    lead = get_lead_by_id(lead_id)
    if not lead:
        return jsonify({"success": False, "message": "Lead not found."}), 404
    delete_lead(lead_id)
    return jsonify({"success": True, "message": "Lead deleted successfully."})


# =============================================================================
# API — Get all leads as JSON
# =============================================================================
@app.route("/api/leads")
def api_leads():
    leads = get_all_leads()
    return jsonify([dict(lead) for lead in leads])


# =============================================================================
# API — Search Buyers Online
# =============================================================================
@app.route("/api/search_buyers", methods=["POST"])
def api_search_buyers():
    """
    Searches for potential buyers online.
    Body JSON: { "query": "...", "serpapi_key": "..." (optional) }
    """
    data      = request.get_json(silent=True) or {}
    query     = (data.get("query") or "").strip()
    api_key   = (data.get("serpapi_key") or SERPAPI_KEY or "").strip()
    num       = min(int(data.get("num", 10)), 20)   # cap at 20

    if not query:
        return jsonify({"success": False, "message": "Search query is required."}), 400

    result = search_buyers(query, api_key=api_key or None, num=num)

    return jsonify({
        "success":    True,
        "results":    result["results"],
        "source":     result["source"],
        "error":      result["error"],
        "query_used": result["query_used"],
        "count":      len(result["results"]),
    })


# =============================================================================
# API — Lookup a Specific Buyer by Name
# =============================================================================
@app.route("/api/lookup_buyer", methods=["POST"])
def api_lookup_buyer():
    """
    Looks up a specific company/buyer by name.
    Body JSON: { "name": "...", "serpapi_key": "..." (optional) }
    """
    data    = request.get_json(silent=True) or {}
    name    = (data.get("name") or "").strip()
    api_key = (data.get("serpapi_key") or SERPAPI_KEY or "").strip()

    if not name:
        return jsonify({"success": False, "message": "Company name is required."}), 400

    result = lookup_buyer(name, api_key=api_key or None)

    if result.get("error"):
        return jsonify({"success": False, "message": result["error"], "company": name})

    return jsonify({"success": True, **result})


# =============================================================================
# API — Generate Custom Email
# =============================================================================
@app.route("/api/generate_email", methods=["POST"])
def api_generate_email():
    """
    Generates a personalised outreach email.
    Body JSON: {
        "company":  "...",
        "platform": "...",
        "website":  "...",
        "niche":    "..." (optional — auto-detected if missing),
        "tone":     "professional" | "warm" | "casual",
        "lead_id":  123  (optional — loads from DB if given)
    }
    """
    data = request.get_json(silent=True) or {}

    # If lead_id provided, load from DB and merge
    lead_id = data.get("lead_id")
    if lead_id:
        lead = get_lead_by_id(int(lead_id))
        if lead:
            data.setdefault("company",  lead["company"])
            data.setdefault("platform", lead["platform"])
            data.setdefault("website",  lead.get("website", ""))

    company = (data.get("company")  or "").strip()
    if not company:
        return jsonify({"success": False, "message": "Company name is required."}), 400

    result = generate_email(
        company_name = company,
        niche        = (data.get("niche")    or "").strip(),
        platform     = (data.get("platform") or "Other").strip(),
        website      = (data.get("website")  or "").strip(),
        tone         = (data.get("tone")     or "professional").strip(),
        sender_name  = SENDER_NAME,
    )

    return jsonify({"success": True, **result})


# =============================================================================
# Run
# =============================================================================
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
