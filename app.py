from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = "pune-community-dev-secret"

# ---------------------------------------------------------------------------
# In-memory "database". Restarting the server resets everything.
# ---------------------------------------------------------------------------

AREAS = ["Wakad", "Baner", "Hinjewadi", "Kothrud", "Viman Nagar", "Aundh"]

CATEGORIES = [
    {"id": "infrastructure", "label": "Infrastructure", "icon": "🛠️"},
    {"id": "traffic", "label": "Traffic", "icon": "🚦"},
    {"id": "events", "label": "Events", "icon": "🗓️"},
    {"id": "other", "label": "Other", "icon": "⋯"},
]

FEED_FILTERS = ["All Updates", "Infrastructure", "Safety", "New Places"]

USER = {
    "name": "Arjun Mehta",
    "neighborhood": "Baner, Pune",
    "avatar": "https://i.pravatar.cc/150?img=13",
}

# Seed posts for the Wakad "Live Updates" home feed
posts = [
    {
        "id": str(uuid.uuid4()),
        "tag": "ALERT",
        "tag_style": "alert",
        "title": "Road work on Datta Mandir Road",
        "body": "Expect heavy congestion near the main junction due to pipeline "
                "maintenance. Diversions are in place.",
        "location": "Datta Mandir Road",
        "status": "In Progress",
        "status_style": "warning",
        "area": "Wakad",
        "category": "infrastructure",
        "image": None,
        "likes": 0,
        "comments": 0,
        "created": datetime(2024, 6, 10, 9, 45),
        "timestamp_label": "15 mins ago",
    },
    {
        "id": str(uuid.uuid4()),
        "tag": "NEW DISCOVERY",
        "tag_style": "discovery",
        "title": "New Cafe in Phoenix Mall area",
        "body": "The Brew Studio just opened its doors! Perfect spot for digital "
                "nomads and weekend brunches. Special 20% opening discount.",
        "location": "Shankar Kalat Nagar",
        "status": "New Opening",
        "status_style": "success",
        "area": "Wakad",
        "category": "other",
        "image": "https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=800&q=80",
        "likes": 24,
        "comments": 8,
        "created": datetime(2024, 6, 10, 7, 30),
        "timestamp_label": "2 hours ago",
    },
    {
        "id": str(uuid.uuid4()),
        "tag": "COMMUNITY",
        "tag_style": "community",
        "title": "Wakad Community Meetup",
        "body": "Discussing the upcoming monsoon preparedness and park renovation "
                "plans. All residents welcome to join.",
        "location": None,
        "status": None,
        "area": "Wakad",
        "category": "events",
        "image": None,
        "likes": 0,
        "comments": 0,
        "created": datetime(2024, 6, 9, 17, 0),
        "timestamp_label": "Yesterday",
        "event_date": {"month": "JUNE", "day": "12", "label": "Central Community Park", "time": "Sunday, 5:00 PM"},
        "attendees": 12,
    },
]

# Seed posts for the "Pune Community" explore/trending feed
trending = [
    {
        "id": str(uuid.uuid4()),
        "area": "Baner",
        "title": "New Park Opening in Baner: Green Space for Families",
        "body": "The new city park near Balewadi High Street is officially open "
                "to the public today with dedicated play areas and jogging trails.",
        "image": "https://images.unsplash.com/photo-1519331379826-f10be5486c6f?w=800&q=80",
        "likes": 124,
        "comments": 42,
        "timestamp_label": "2h ago",
    },
    {
        "id": str(uuid.uuid4()),
        "area": "Wakad",
        "title": "Wakad Flyover Nears Completion: Traffic Diversion Update",
        "body": "Final asphalt layering has begun on the Wakad-Hinjewadi flyover. "
                "Commuters are advised to plan alternate routes this week.",
        "image": "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=800&q=80",
        "likes": 89,
        "comments": 12,
        "timestamp_label": "5h ago",
    },
    {
        "id": str(uuid.uuid4()),
        "area": "Hinjewadi",
        "title": "Scheduled Water Cut: Hinjewadi Phase 1 & 2",
        "body": "Maintenance work at the main reservoir. Supply will be suspended "
                "this Sunday from 9:00 AM to 5:00 PM. Plan your storage accordingly.",
        "image": None,
        "alert": True,
        "posted_by": "PMC Official",
        "likes": 0,
        "comments": 0,
        "timestamp_label": "10h ago",
    },
    {
        "id": str(uuid.uuid4()),
        "area": "Kothrud",
        "title": "Art in the Park: Kothrud Community Cultural Festival",
        "body": "Join local artists and musicians this weekend for a celebration "
                "of Pune's heritage. Free entry for all residents.",
        "image": "https://images.unsplash.com/photo-1533174072545-7a4b6ad7a6c3?w=800&q=80",
        "likes": 312,
        "comments": 56,
        "timestamp_label": "1d ago",
    },
]

drafts = []


def area_badge_class(area: str) -> str:
    return f"badge-{area.lower().replace(' ', '-')}"


app.jinja_env.filters["area_badge_class"] = area_badge_class


# ---------------------------------------------------------------------------
# Page routes
# ---------------------------------------------------------------------------

@app.route("/")
@app.route("/home")
def home():
    active_filter = request.args.get("filter", "All Updates")
    if active_filter == "All Updates":
        visible = posts
    else:
        visible = [p for p in posts if p["category"] == active_filter.lower()
                   or (active_filter == "Safety" and p["category"] == "traffic")
                   or (active_filter == "New Places" and p["category"] == "other")]
    return render_template(
        "home.html",
        active_page="home",
        user=USER,
        area="Wakad",
        filters=FEED_FILTERS,
        active_filter=active_filter,
        posts=sorted(visible, key=lambda p: p["created"], reverse=True),
    )


@app.route("/explore")
def explore():
    query = request.args.get("q", "").strip().lower()
    area_param = request.args.get("area")  # only present once the user taps a chip
    active_area = area_param or "Wakad"

    results = trending
    if query:
        results = [
            t for t in results
            if query in t["title"].lower()
            or query in t["body"].lower()
            or query in t["area"].lower()
        ]
    elif area_param:
        results = [t for t in results if t["area"] == area_param]
    return render_template(
        "explore.html",
        active_page="explore",
        user=USER,
        areas=AREAS,
        active_area=active_area,
        query=request.args.get("q", ""),
        trending=results,
    )


@app.route("/post")
def post_composer():
    return render_template(
        "post.html",
        active_page="post",
        user=USER,
        categories=CATEGORIES,
        neighborhood=USER["neighborhood"],
        draft_count=len(drafts),
    )


@app.route("/profile")
def profile():
    return render_template("profile.html", active_page="profile", user=USER, post_count=len(posts))


# ---------------------------------------------------------------------------
# JSON / interactive endpoints
# ---------------------------------------------------------------------------

@app.route("/api/posts", methods=["POST"])
def create_post():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    category = data.get("category") or "other"

    if not text:
        return jsonify({"ok": False, "error": "Post text can't be empty."}), 400
    if len(text) > 500:
        return jsonify({"ok": False, "error": "Post text exceeds 500 characters."}), 400

    cat_meta = next((c for c in CATEGORIES if c["id"] == category), CATEGORIES[-1])

    new_post = {
        "id": str(uuid.uuid4()),
        "tag": cat_meta["label"].upper(),
        "tag_style": "community",
        "title": text[:60] + ("…" if len(text) > 60 else ""),
        "body": text,
        "location": data.get("location") or USER["neighborhood"],
        "status": None,
        "area": "Wakad",
        "category": category,
        "image": None,
        "likes": 0,
        "comments": 0,
        "created": datetime.now(),
        "timestamp_label": "Just now",
    }
    posts.insert(0, new_post)
    return jsonify({"ok": True, "post_id": new_post["id"]})


@app.route("/api/drafts", methods=["POST"])
def save_draft():
    data = request.get_json(force=True)
    drafts.append({
        "id": str(uuid.uuid4()),
        "text": data.get("text", ""),
        "category": data.get("category"),
        "saved_at": datetime.now().isoformat(),
    })
    return jsonify({"ok": True, "draft_count": len(drafts)})


@app.route("/api/posts/<post_id>/like", methods=["POST"])
def like_post(post_id):
    for collection in (posts, trending):
        for p in collection:
            if p["id"] == post_id:
                liked_key = f"liked:{post_id}"
                already_liked = session.get(liked_key, False)
                if already_liked:
                    p["likes"] = max(0, p["likes"] - 1)
                    session[liked_key] = False
                else:
                    p["likes"] += 1
                    session[liked_key] = True
                return jsonify({"ok": True, "likes": p["likes"], "liked": session[liked_key]})
    return jsonify({"ok": False, "error": "Post not found"}), 404


@app.route("/api/posts/<post_id>/comment", methods=["POST"])
def comment_post(post_id):
    for collection in (posts, trending):
        for p in collection:
            if p["id"] == post_id:
                p["comments"] += 1
                return jsonify({"ok": True, "comments": p["comments"]})
    return jsonify({"ok": False, "error": "Post not found"}), 404


@app.route("/api/area", methods=["POST"])
def set_area():
    data = request.get_json(force=True)
    area = data.get("area", "Wakad")
    return jsonify({"ok": True, "area": area})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
