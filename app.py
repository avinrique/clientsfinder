import csv
import io
import math
import os
import re
from datetime import date

from flask import (
    Flask, render_template, request, redirect, url_for, flash,
    jsonify, Response,
)
from werkzeug.utils import secure_filename
from config import SECRET_KEY, BANGALORE_AREAS, CATEGORIES, CATEGORY_GROUPS, PRIORITIES
from db.database import (
    init_db, search_businesses, get_stats, get_business, get_notes,
    update_status, insert_note, query, update_priority, update_followup,
    update_image, get_hot_leads, get_upcoming_followups,
)

app = Flask(__name__)
app.secret_key = SECRET_KEY

STATUSES = ["new", "contacted", "interested", "converted", "not_interested"]
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "images")


def _clean_phone(phone):
    """Strip formatting from phone number, return digits only."""
    return re.sub(r'[^0-9]', '', phone)


def _is_mobile(phone):
    """Check if a cleaned phone number is an Indian mobile number."""
    digits = _clean_phone(phone)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    if len(digits) == 10 and digits[0] in "6789":
        return True
    return False


def _whatsapp_link(phone):
    """Generate WhatsApp link for mobile numbers."""
    digits = _clean_phone(phone)
    if len(digits) == 12 and digits.startswith("91"):
        return f"https://wa.me/{digits}"
    if len(digits) == 10 and digits[0] in "6789":
        return f"https://wa.me/91{digits}"
    return ""


@app.template_filter("whatsapp_url")
def whatsapp_url_filter(phone):
    return _whatsapp_link(phone)


@app.template_filter("is_mobile")
def is_mobile_filter(phone):
    return _is_mobile(phone)


@app.template_filter("clean_phone")
def clean_phone_filter(phone):
    return _clean_phone(phone)


@app.context_processor
def inject_now():
    return {"now": date.today().isoformat()}


@app.before_request
def setup():
    init_db()


# ── Dashboard ──────────────────────────────────────────────────────
@app.route("/")
def dashboard():
    stats = get_stats()
    hot_leads = get_hot_leads(5)
    upcoming = get_upcoming_followups(5)
    return render_template(
        "dashboard.html", stats=stats, hot_leads=hot_leads,
        upcoming_followups=upcoming, category_groups=CATEGORY_GROUPS,
    )


# ── Leads list ─────────────────────────────────────────────────────
@app.route("/leads")
def leads():
    q = request.args.get("q", "")
    category = request.args.get("category", "")
    area = request.args.get("area", "")
    status = request.args.get("status", "")
    has_website = request.args.get("has_website", "")
    category_group = request.args.get("category_group", "")
    priority = request.args.get("priority", "")
    page = int(request.args.get("page", 1))

    hw = None
    if has_website == "0":
        hw = False
    elif has_website == "1":
        hw = True

    rows, total = search_businesses(
        q=q, category=category, area=area, status=status,
        has_website=hw, category_group=category_group, priority=priority,
        page=page, per_page=25,
    )
    total_pages = max(1, math.ceil(total / 25))

    # Build query string for pagination (without page param)
    qs_parts = []
    if q: qs_parts.append(f"q={q}")
    if category: qs_parts.append(f"category={category}")
    if area: qs_parts.append(f"area={area}")
    if status: qs_parts.append(f"status={status}")
    if has_website: qs_parts.append(f"has_website={has_website}")
    if category_group: qs_parts.append(f"category_group={category_group}")
    if priority: qs_parts.append(f"priority={priority}")
    pagination_qs = "&".join(qs_parts)

    # Get unique values for filter dropdowns
    cat_rows = query("SELECT DISTINCT category FROM businesses ORDER BY category")
    area_rows = query("SELECT DISTINCT area FROM businesses ORDER BY area")
    group_rows = query("SELECT DISTINCT category_group FROM businesses ORDER BY category_group")

    return render_template(
        "leads.html",
        leads=rows, total=total, page=page, total_pages=total_pages,
        q=q, category=category, area=area, status=status,
        has_website=has_website, pagination_qs=pagination_qs,
        category_group=category_group, priority=priority,
        categories=[r["category"] for r in cat_rows],
        areas=[r["area"] for r in area_rows],
        groups=[r["category_group"] for r in group_rows],
        statuses=STATUSES, priorities=PRIORITIES,
    )


# ── Lead detail ────────────────────────────────────────────────────
@app.route("/leads/<int:lead_id>")
def lead_detail(lead_id):
    lead = get_business(lead_id)
    if not lead:
        flash("Lead not found.", "error")
        return redirect(url_for("leads"))
    notes = get_notes(lead_id)
    return render_template(
        "lead_detail.html", lead=lead, notes=notes, statuses=STATUSES,
        priorities=PRIORITIES,
    )


@app.route("/leads/<int:lead_id>/status", methods=["POST"])
def change_status(lead_id):
    status = request.form.get("status", "")
    if status in STATUSES:
        update_status(lead_id, status)
        flash(f"Status updated to {status}.", "success")
    return redirect(url_for("lead_detail", lead_id=lead_id))


@app.route("/leads/<int:lead_id>/priority", methods=["POST"])
def change_priority(lead_id):
    priority = request.form.get("priority", "")
    if priority in PRIORITIES:
        update_priority(lead_id, priority)
        flash(f"Priority updated to {priority}.", "success")
    return redirect(url_for("lead_detail", lead_id=lead_id))


@app.route("/leads/<int:lead_id>/followup", methods=["POST"])
def set_followup(lead_id):
    date = request.form.get("next_followup", "").strip()
    update_followup(lead_id, date)
    flash("Follow-up date updated.", "success")
    return redirect(url_for("lead_detail", lead_id=lead_id))


@app.route("/leads/<int:lead_id>/upload-image", methods=["POST"])
def upload_image(lead_id):
    field = request.form.get("field", "image_path")
    if field not in ("image_path", "menu_image_path"):
        field = "image_path"

    file = request.files.get("image")
    if not file or not file.filename:
        flash("No file selected.", "error")
        return redirect(url_for("lead_detail", lead_id=lead_id))

    ext = os.path.splitext(secure_filename(file.filename))[1] or ".jpg"
    suffix = "_menu" if field == "menu_image_path" else ""
    filename = f"{lead_id}{suffix}{ext}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    rel_path = f"images/{filename}"
    update_image(lead_id, field, rel_path)
    flash("Image uploaded.", "success")
    return redirect(url_for("lead_detail", lead_id=lead_id))


@app.route("/leads/<int:lead_id>/notes", methods=["POST"])
def add_note(lead_id):
    content = request.form.get("content", "").strip()
    if content:
        insert_note(lead_id, content)
        flash("Note added.", "success")
    return redirect(url_for("lead_detail", lead_id=lead_id))


# ── CSV Export ─────────────────────────────────────────────────────
@app.route("/leads/export")
def export_csv():
    q = request.args.get("q", "")
    category = request.args.get("category", "")
    area = request.args.get("area", "")
    status = request.args.get("status", "")
    has_website = request.args.get("has_website", "")
    category_group = request.args.get("category_group", "")
    priority = request.args.get("priority", "")

    hw = None
    if has_website == "0":
        hw = False
    elif has_website == "1":
        hw = True

    rows, _ = search_businesses(
        q=q, category=category, area=area, status=status,
        has_website=hw, category_group=category_group, priority=priority,
        page=1, per_page=10000,
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Category", "Category Group", "Area", "Address", "Phone",
                      "Has Website", "Website URL", "Google Rating", "Status",
                      "Priority", "Lead Score", "Next Follow-up"])
    for r in rows:
        writer.writerow([
            r["name"], r["category"], r["category_group"], r["area"],
            r["address"], r["phone"],
            "Yes" if r["has_website"] else "No", r["website_url"],
            r["google_rating"], r["status"], r["priority"],
            r["lead_score"], r["next_followup"],
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads.csv"},
    )


# ── API ────────────────────────────────────────────────────────────
@app.route("/api/leads")
def api_leads():
    q = request.args.get("q", "")
    rows, total = search_businesses(q=q, page=1, per_page=50)
    return jsonify({
        "total": total,
        "leads": [dict(r) for r in rows],
    })


@app.route("/api/leads/<int:lead_id>/status", methods=["POST"])
def api_change_status(lead_id):
    data = request.get_json(force=True)
    status = data.get("status", "")
    if status in STATUSES:
        update_status(lead_id, status)
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "Invalid status"}), 400


@app.route("/api/leads/<int:lead_id>/priority", methods=["POST"])
def api_change_priority(lead_id):
    data = request.get_json(force=True)
    priority = data.get("priority", "")
    if priority in PRIORITIES:
        update_priority(lead_id, priority)
        return jsonify({"ok": True, "priority": priority})
    return jsonify({"ok": False, "error": "Invalid priority"}), 400


@app.route("/api/leads/<int:lead_id>/followup", methods=["POST"])
def api_set_followup(lead_id):
    data = request.get_json(force=True)
    date = data.get("next_followup", "")
    update_followup(lead_id, date)
    return jsonify({"ok": True})


# ── Scraper UI ─────────────────────────────────────────────────────
@app.route("/scraper")
def scraper_page():
    return render_template(
        "scraper.html", categories=CATEGORIES, areas=BANGALORE_AREAS,
    )


@app.route("/scraper/run", methods=["POST"])
def scraper_run():
    categories = request.form.getlist("categories")
    areas = request.form.getlist("areas")

    if not categories or not areas:
        flash("Select at least one category and one area.", "error")
        return redirect(url_for("scraper_page"))

    from scraper.runner import run_scraper
    try:
        run_scraper(categories, areas)
        flash("Scraper completed! Check the leads page for new entries.", "success")
    except Exception as e:
        flash(f"Scraper error: {e}", "error")

    return redirect(url_for("scraper_page"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)
