import os
from flask import Flask, render_template, request, redirect, url_for
import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-insecure-key")

# In-memory storage for items
items = []
next_id = 1

# Hardcoded demo user and their accountability partner
DEMO_USER = "Alex"
PARTNER_USER = "Jordan"

@app.route("/")
def index():
    filter_status = request.args.get("filter", "all")
    user = request.args.get("user", DEMO_USER)
    partner = request.args.get("partner", PARTNER_USER)
    
    # Determine if current user is the owner
    is_owner = (user == DEMO_USER)
    
    # Get items for display
    if is_owner:
        display_items = items
    else:
        # Partner sees only the partner's view (they can see all items but with limited edit)
        display_items = items
    
    # Apply filter
    if filter_status == "active":
        display_items = [item for item in display_items if not item["done"]]
    elif filter_status == "completed":
        display_items = [item for item in display_items if item["done"]]
    
    # Add a "nudge" flag for items not checked in today
    today = datetime.date.today().isoformat()
    for item in display_items:
        item["needs_nudge"] = (not item["done"] and item.get("date_added") != today)
    
    return render_template(
        "index.html",
        items=display_items,
        user=user,
        partner=partner,
        is_owner=is_owner,
        filter_status=filter_status
    )

@app.route("/add", methods=["POST"])
def add_item():
    global next_id
    task = request.form.get("task", "").strip()
    if task:
        items.append({
            "id": next_id,
            "task": task,
            "done": False,
            "date_added": datetime.date.today().isoformat(),
            "category": detect_category(task)
        })
        next_id += 1
    return redirect(url_for("index"))

@app.route("/toggle/<int:item_id>", methods=["POST"])
def toggle_item(item_id):
    for item in items:
        if item["id"] == item_id:
            item["done"] = not item["done"]
            if item["done"]:
                item["date_completed"] = datetime.date.today().isoformat()
            else:
                item["date_completed"] = None
            break
    return redirect(url_for("index"))

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    global items
    items = [item for item in items if item["id"] != item_id]
    return redirect(url_for("index"))

@app.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        return redirect(url_for("index"))
    
    if request.method == "POST":
        task = request.form.get("task", "").strip()
        if task:
            item["task"] = task
            item["category"] = detect_category(task)
        return redirect(url_for("index"))
    
    return render_template("edit.html", item=item)

def detect_category(text):
    """Simple auto-tagging based on keywords"""
    text_lower = text.lower()
    if any(word in text_lower for word in ["medication", "meds", "pill", "prescription"]):
        return "medication"
    elif any(word in text_lower for word in ["therapy", "therapist", "counsel", "homework", "cbt"]):
        return "therapy"
    elif any(word in text_lower for word in ["sleep", "bedtime", "nap", "rest"]):
        return "sleep"
    elif any(word in text_lower for word in ["journal", "write", "diary"]):
        return "journaling"
    elif any(word in text_lower for word in ["exercise", "workout", "run", "yoga", "walk"]):
        return "exercise"
    elif any(word in text_lower for word in ["friend", "call", "text", "social"]):
        return "social"
    elif any(word in text_lower for word in ["eat", "meal", "breakfast", "lunch", "dinner", "food"]):
        return "nutrition"
    else:
        return "general"

# Pre-populate with some example items
items.append({
    "id": next_id,
    "task": "Take morning medication",
    "done": False,
    "date_added": datetime.date.today().isoformat(),
    "category": "medication"
})
next_id += 1
items.append({
    "id": next_id,
    "task": "Journal for 10 minutes",
    "done": False,
    "date_added": datetime.date.today().isoformat(),
    "category": "journaling"
})
next_id += 1
items.append({
    "id": next_id,
    "task": "Call therapist about appointment",
    "done": False,
    "date_added": datetime.date.today().isoformat(),
    "category": "therapy"
})
next_id += 1
items.append({
    "id": next_id,
    "task": "Sleep by 11pm",
    "done": False,
    "date_added": datetime.date.today().isoformat(),
    "category": "sleep"
})
next_id += 1

if __name__ == "__main__":
    app.run(debug=True, port=5000)
# recheck this
