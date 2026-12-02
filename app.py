from flask import Flask, render_template, request, redirect, session, url_for, jsonify, flash
import sqlite3, os
from functools import wraps
from gtts import gTTS
import io
import uuid
from datetime import datetime, date, timedelta

from langdetect import detect

import speech_recognition as sr
from nlp_data import DOUBT_PATTERNS,PRODUCT_DOUBTS


def ask_bot(question):
    response = client.chat_completion(
        messages=[
            {"role": "user", "content": question}
        ],
        max_tokens=200
    )
    
    return response.choices[0].message.content

app = Flask(__name__)
app.secret_key = "shelearn_secret_key"
feedback_data = []

AUDIO_FOLDER = "static/audio"
os.makedirs(AUDIO_FOLDER, exist_ok=True)



#==========for pdf download======
import os
from utils.pdf_generator import generate_mela_pdf

if not os.path.exists("static/mela_instructions.pdf"):
    generate_mela_pdf()
    
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "database.db")

# ============== DB CONNECTION =============
def db():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    return con

# ============ LOGIN REQUIRED =================
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return wrap

# ============= ADMIN REQUIRED =================
def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if session.get("role") != "admin":
            return redirect("/login")
        return f(*args, **kwargs)
    return wrap


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/user/home")
def user_home():
    if "user" not in session:
        return redirect("/user/login")

    return render_template("home.html")

# ================= USER LOGIN =================
@app.route("/user/login", methods=["GET", "POST"])
def user_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        con = db()
        user = con.execute("""
            SELECT * FROM users
            WHERE username=? AND password=? AND role='user'
        """, (username, password)).fetchone()
        con.close()

        if user:
            session.clear()
            session["role"] = "user"
            session["user"] = user["username"]
            session["user_email"] = user["username"]
            return redirect("/user/home")

        return render_template("user_login.html", error="Invalid login")

    return render_template("user_login.html")

#=================FORGOT PASSWORD=================
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()

        if user:
            # store email in session temporarily
            session['reset_email'] = email
            return redirect('/reset-password')
        else:
            return render_template('forgot_password.html', error="Email not found")

    return render_template('forgot_password.html')

#===============RESET PASSWORD===============
@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_email' not in session:
        return redirect('/forgot-password')

    if request.method == 'POST':
        new_password = request.form['password']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("UPDATE users SET password=? WHERE email=?",
                    (new_password, session['reset_email']))

        conn.commit()
        conn.close()

        session.pop('reset_email', None)

        return redirect('/user/login')

    return render_template('reset_password.html')


# ================= USER REGISTER =================
@app.route('/user/register', methods=['GET', 'POST'])
def user_register():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        password = request.form['password']

        username = email   # use email as login username

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO users (first_name, last_name, username, email, password, role)
            VALUES (?, ?, ?, ?, ?, 'user')
        """, (first_name, last_name, username, email, password))

        conn.commit()
        conn.close()

        return redirect('/user/login')

    return render_template('user_register.html')

# ================= ADMIN LOGIN =================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        con = db()
        admin = con.execute("""
            SELECT * FROM users
            WHERE username=? AND password=? AND role='admin'
        """, (username, password)).fetchone()
        con.close()

        if admin:
            session.clear()
            session["role"] = "admin"
            session["admin"] = username
            return redirect("/admin/dashboard")

        return render_template("login.html", error="Invalid admin login")

    return render_template("login.html")

# ========== LOGOUT ============
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ============= HOME ==================
@app.route("/")
def home():
    return render_template("home.html")


# ============= CHATBOT PAGE ==================
@app.route("/chatbot")
def chatbot():
    return render_template("chatbot.html")

# ----------- CONTEXT (PRODUCT SESSION) ------------

@app.route("/set_product", methods=["POST"])
def set_product():
    data = request.get_json()

    session["current_product"] = data.get("product")
    session["current_category"] = data.get("category")

    # 🔥 IMPORTANT: reset skill
    session["current_skill"] = ""

    return jsonify({"status": "ok"})

@app.route("/get_context")
def get_context():
    return jsonify({
        "product": session.get("current_product", "")
    })


# ------------ CHATBOT API (LOGIC) ---------
# -------- LESSON SECTION ----------
@app.route("/chatbot_api", methods=["POST"])
def chatbot_api():

    LESSON_KEYWORDS = {
        "tailoring": ["തയ്യൽ","തുന്നൽ","tailoring","sewing"],
        "resin": ["റെസിൻ","റെസിന്","ക്ലോക്ക്","resin","clock"],
        "bag": ["ബാഗ്","bag","handbag"],
        "frock": ["ഫ്രോക്ക്","ഉടുപ്പ്","frock","dress"],
        "sweater": ["സ്വെറ്റർ","sweater","jumper"],
        "crochet": ["ക്രോശെ","crochet"]
    }

    data = request.get_json()
    user_text = data.get("message", "").lower()
    selected_language = data.get("language", "en")  # 'ml' or 'en'

    con = db()

    # ==============================
    # ✅ SKILL DETECTION (FIXED)
    # ==============================
    clean_text = user_text.replace(" ", "")
    detected_skill = None

    for skill, keywords in LESSON_KEYWORDS.items():
        for word in keywords:
            clean_word = word.lower().replace(" ", "")

            if clean_word in clean_text or clean_text in clean_word:
                detected_skill = skill
                break
        if detected_skill:
            break

    # ==============================
    # ✅ FETCH LESSON
    # ==============================
    if detected_skill:

        # 🔥 Exact language match (FIXED)
        if selected_language == "ml":
            lesson = con.execute(
                "SELECT * FROM lessons WHERE skill_name=? AND (language='ml' OR language='Malayalam')",
                (detected_skill,)
            ).fetchone()
        else:
            lesson = con.execute(
                "SELECT * FROM lessons WHERE skill_name=? AND (language='en' OR language='English')",
                (detected_skill,)
            ).fetchone()

        # 🔁 Fallback to English if not found
        if not lesson:
            lesson = con.execute(
                "SELECT * FROM lessons WHERE skill_name=? AND (language='en' OR language='English')",
                (detected_skill,)
            ).fetchone()

        # ==============================
        # ✅ RESPONSE
        # ==============================
        if lesson:
            session["current_skill"] = detected_skill

            # Steps based on selected language
            if selected_language == "ml":
                steps = [
                    "ആമുഖം വായിക്കുക",
                    "വീഡിയോ കാണുക",
                    "പരിശീലിക്കുക",
                    "സംശയം ചോദിക്കുക"
                ]
            else:
                steps = [
                    "Read the introduction",
                    "Watch the video",
                    "Practice",
                    "Ask your doubts"
                ]

            con.close()

            return jsonify({
                "response": lesson["intro"],
                "video_url": lesson["video_url"],
                "steps": steps
            })

    # ==============================
    # ❌ NOT FOUND
    # ==============================
    con.close()

    return jsonify({
        "response": "ഈ വിഷയത്തിൽ പാഠം കണ്ടെത്തിയില്ല." if selected_language=="ml"
                   else "No lesson found for this topic."
    })

# -------- DOUBT SECTION ----------

@app.route("/doubt_api", methods=["POST"])
def doubt_api():
    import random   

    data = request.get_json()
    question = data.get("message", "").lower()
    selected_language = data.get("language", "en")  # 'ml' or 'en'
    clean_question = question.replace(" ", "")

    current_skill = session.get("current_skill", "")
    current_product = session.get("current_product", "")
    history = session.get("chat_history", [])

    history.append({"user": question})

    # ================= PRODUCT DOUBTS =================
    # 🔥 FIX: removed "and not current_skill"
    if current_product:
        product_data = PRODUCT_DOUBTS.get(current_product, {})

        for topic in product_data.values():
            for word in topic["keywords"]:

                if word.lower().replace(" ", "") in clean_question or clean_question in word.lower().replace(" ", ""):

                    prefixes = [
                        "Good question!" if selected_language=="en" else "നല്ല ചോദ്യം!",
                        "Sure, I can help!" if selected_language=="en" else "ശരി, ഞാൻ സഹായിക്കാം!",
                        "Here's how to do it:" if selected_language=="en" else "ഇത് ഇങ്ങനെ ചെയ്യാം:",
                        "Note:" if selected_language=="en" else "ശ്രദ്ധിക്കുക:"
                    ]

                    prefix = random.choice(prefixes)

                    # 🔥 safe language fallback
                    answer_text = topic["answer"].get(
                        selected_language,
                        topic["answer"].get("en")
                    )

                    final_answer = (
                        f"{prefix}\n\n{answer_text}\n\n👉 "
                        + ("Do you have another doubt?" if selected_language=="en"
                           else "ഇതുമായി ബന്ധപ്പെട്ട മറ്റൊരു സംശയം ഉണ്ടോ?")
                    )

                    history.append({"bot": final_answer})
                    session["chat_history"] = history

                    return jsonify({"response": final_answer})

        # 🔥 fallback (product context)
        fallback = (
            "Can you clarify more?"
            if selected_language=="en"
            else f"നിങ്ങൾ {current_product} നിർമ്മിക്കുകയാണ്. കൂടുതൽ വ്യക്തമാക്കാമോ?"
        )

        history.append({"bot": fallback})
        session["chat_history"] = history
        return jsonify({"response": fallback})

    # ================= SKILL DOUBTS =================
    if current_skill:
        skill_data = DOUBT_PATTERNS.get(current_skill, {})

        for topic_name, topic in skill_data.items():

            # 🔥 crochet → English only
            lang_to_use = "en" if current_skill == "crochet" else selected_language

            for word in topic["keywords"]:

                if word.lower().replace(" ", "") in clean_question or clean_question in word.lower().replace(" ", ""):

                    prefixes = [
                        "Good question!" if lang_to_use=="en" else "നല്ല ചോദ്യം!",
                        "Sure, I can help!" if lang_to_use=="en" else "ശരി, ഞാൻ സഹായിക്കാം!",
                        "Here's how to do it:" if lang_to_use=="en" else "ഇത് ഇങ്ങനെ ചെയ്യാം:",
                        "Note:" if lang_to_use=="en" else "ശ്രദ്ധിക്കുക:"
                    ]

                    prefix = random.choice(prefixes)

                    answer_text = topic["answer"].get(
                        lang_to_use,
                        topic["answer"].get("en")
                    )

                    final_answer = (
                        f"{prefix}\n\n{answer_text}\n\n👉 "
                        + ("Do you have another doubt?" if lang_to_use=="en"
                           else "ഇതുമായി ബന്ധപ്പെട്ട മറ്റൊരു സംശയം ഉണ്ടോ?")
                    )

                    history.append({"bot": final_answer})
                    session["chat_history"] = history

                    return jsonify({"response": final_answer})

    # ================= GLOBAL FALLBACK =================
    fallback_responses = [
        "Can you rephrase?" if selected_language=="en" else "ഇത് കുറച്ച് കൂടുതൽ വ്യക്തമാക്കാമോ?",
        "I didn't understand, try again?" if selected_language=="en" else "ഞാൻ മനസ്സിലാക്കിയില്ല, വീണ്ടും ചോദിക്കാമോ?",
        "I can help if asked differently." if selected_language=="en" else "വേറൊരു രീതിയിൽ ചോദിച്ചാൽ ഞാൻ സഹായിക്കാം.",
        "Can you clarify?" if selected_language=="en" else "നിങ്ങൾ ചോദിക്കുന്നത് കൂടുതൽ വ്യക്തമാക്കാമോ?"
    ]

    fallback = random.choice(fallback_responses)

    history.append({"bot": fallback})
    session["chat_history"] = history

    return jsonify({"response": fallback})

# ============== PRODUCT ================
@app.route("/product")
def product():
    return render_template("product.html")


# ================= USER FEEDBACK =================
@app.route('/feedback', methods=['GET', 'POST'])
def feedback():

    if request.method == 'POST':

        name = session.get("user_email")   # 🔥 auto from login

        skill = request.form.get('skill')
        event = request.form.get('event')
        items_sold = int(request.form.get('items_sold'))
        price = int(request.form.get('price'))
        experience = request.form.get('experience')
        rating = int(request.form.get('rating'))

        total_income = items_sold * price

        con = db()

        con.execute("""
            INSERT INTO feedback 
            (name, skill, event, items_sold, price, total_income, experience, rating)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, skill, event, items_sold, price, total_income, experience, rating))

        con.commit()
        con.close()
        
        
        flash("Feedback submitted successfully!", "success")
        return redirect(url_for('feedback'))

    return render_template('feedback.html')

# ================= ADMIN FEEDBACK =================
@app.route('/admin/feedback')
def admin_feedback():

    con = db()

    # get all feedback rows
    feedbacks = con.execute("SELECT * FROM feedback").fetchall()

    # ===== CALCULATIONS =====
    total_income = sum(f['total_income'] for f in feedbacks)
    total_items = sum(f['items_sold'] for f in feedbacks)

    avg_rating = round(
        sum(f['rating'] for f in feedbacks) / len(feedbacks), 1
    ) if feedbacks else 0

    # ===== TOP EVENT =====
    event_count = {}
    for f in feedbacks:
        event_count[f['event']] = event_count.get(f['event'], 0) + 1

    top_event = max(event_count, key=event_count.get) if event_count else "N/A"

    con.close()

    return render_template(
        'admin_feedback.html',
        feedbacks=feedbacks,
        total_income=total_income,
        total_items=total_items,
        avg_rating=avg_rating,
        top_event=top_event
    )

# ================== EVENTS ==================
@app.route("/events")
def events():
    con = db()

    user_skills = session.get("current_skill")
    skills = []

    if user_skills:
        skills = [s.strip().lower() for s in user_skills.split(",")]

    # ---------------- GET EVENTS ----------------
    rows = con.execute("SELECT * FROM events ORDER BY date DESC").fetchall()

    all_events = []
    today = date.today()

    for e in rows:
        e = dict(e)  # 🔥 FIX for sqlite row

        reg_start = e.get("registration_start")
        reg_end = e.get("registration_end")

        # ---------- Handle NULL safely ----------
        if reg_start and reg_end:
            reg_start = datetime.strptime(reg_start, "%Y-%m-%d").date()
            reg_end = datetime.strptime(reg_end, "%Y-%m-%d").date()

            days_left = (reg_end - today).days

            if today < reg_start:
                e["reg_status"] = "Not Started"
                e["reg_class"] = "text-gray-400"

            elif today > reg_end:
                e["reg_status"] = "Closed"
                e["reg_class"] = "text-red-500"

            elif days_left == 0:
                e["reg_status"] = "Last Day"
                e["reg_class"] = "text-red-400"

            elif days_left <= 2:
                e["reg_status"] = "Closing Soon"
                e["reg_class"] = "text-yellow-400"

            else:
                e["reg_status"] = "Open"
                e["reg_class"] = "text-green-400"

            e["days_left"] = max(days_left, 0)

        else:
            e["reg_status"] = "Open"
            e["reg_class"] = "text-green-400"
            e["days_left"] = None

        all_events.append(e)

    # ---------------- SPLIT EVENTS ----------------
    recommended_events = []
    other_events = []

    for e in all_events:
        if e["skill"] and e["skill"].lower() in skills:
            recommended_events.append(e)
        else:
            other_events.append(e)

    # ---------------- REGISTERED EVENTS ----------------
    user_regs = []
    submitted_events = []

    if "user_email" in session:

        # Registered
        rows = con.execute("""
            SELECT event_id FROM event_registrations
            WHERE email=?
        """, (session["user_email"],)).fetchall()

        user_regs = [r["event_id"] for r in rows]

        # 🔥 Submitted products
        rows = con.execute("""
            SELECT event_id FROM event_products
            WHERE user_email=?
        """, (session["user_email"],)).fetchall()

        submitted_events = [r["event_id"] for r in rows]

    con.close()

    return render_template(
        "events.html",
        recommended_events=recommended_events,
        other_events=other_events,
        user_regs=user_regs,
        submitted_events=submitted_events,
        current_skill=user_skills
    )
# ---------------- EVENT REGISTER ----------------
@app.route("/event/<int:event_id>/register", methods=["GET", "POST"])
def event_register(event_id):

    con = db()
    event = con.execute(
        "SELECT * FROM events WHERE id=?", (event_id,)
    ).fetchone()

    if not event:
        con.close()
        return redirect("/events")

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()

        if not (name and email and phone):
            con.close()
            return "All fields are required!", 400

        # ✅ FIXED HERE
        exists = con.execute("""
            SELECT * FROM event_registrations
            WHERE email=? AND event_id=?
        """, (email, event_id)).fetchone()

        if exists:
            con.close()
            return "You have already registered!", 400

        # ✅ FIXED HERE
        con.execute("""
            INSERT INTO event_registrations (name, email, phone, event_id)
            VALUES (?,?,?,?)
        """, (name, email, phone, event_id))

        con.commit()
        con.close()

        flash("Successfully submitted ✅", "success")
        return redirect("/events")

    con.close()
    return render_template("event_register.html", event=event)

# ---------------- SUBMIT PRODUCT ----------------
# ---------------- PRODUCT SUBMISSION PAGE ----------------
@app.route("/event/<int:event_id>/product", methods=["GET", "POST"])
def product_submit(event_id):

    con = db()

    # ---------------- GET EVENT ----------------
    event = con.execute(
        "SELECT * FROM events WHERE id=?", (event_id,)
    ).fetchone()

    if not event:
        con.close()
        return redirect("/events")

    # 🔥 Get logged user email (important)
    user_email = session.get("user_email")

    if not user_email:
        flash("Please login first", "error")
        return redirect("/login")

    # 🔥 Prevent submission if registration closed
    if event["registration_end"]:
        from datetime import datetime, date
        reg_end = datetime.strptime(event["registration_end"], "%Y-%m-%d").date()

        if date.today() > reg_end:
            flash("Submission closed for this event!", "error")
            return redirect("/events")

    # ---------------- POST ----------------
    if request.method == "POST":

        product_name = request.form.get("product_name")
        category = request.form.get("category")
        price = request.form.get("price")
        image = request.files.get("image")

        # 🔥 CHECK DUPLICATE SUBMISSION
        existing = con.execute("""
            SELECT id FROM event_products
            WHERE event_id=? AND user_email=?
        """, (event_id, user_email)).fetchone()

        if existing:
            con.close()
            flash("You already submitted a product for this event!", "warning")
            return redirect("/events")

        # ---------------- IMAGE UPLOAD ----------------
        filename = None

        if image and image.filename:
            filename = f"{uuid.uuid4().hex}_{image.filename}"
            os.makedirs("static/uploads", exist_ok=True)
            image.save(os.path.join("static/uploads", filename))

        # ---------------- INSERT ----------------
        con.execute("""
        INSERT INTO event_products
        (event_id, user_email, product_name, category, price, image)
        VALUES (?,?,?,?,?,?)
        """, (event_id, user_email, product_name, category, price, filename))

        con.commit()
        con.close()

        flash("Product submitted successfully 🎉", "success")
        return redirect("/events")

    con.close()
    return render_template("product_submit.html", event=event)
# =========================================================
# ADMIN DASHBOARD
# =========================================================
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    return render_template("admin_dashboard.html")


# ============= ADMIN: MANAGE PRODUCTS =====================
@app.route('/admin/products')
def admin_products():
    con = db()
    cur = con.cursor()
    cur.execute("""
        SELECT event_id, user_email, product_name, category, price, image
        FROM event_products
        ORDER BY id DESC
    """)
    products = cur.fetchall()
    con.close()

    return render_template('admin_products.html', products=products)

#=============== ADMIN:USER REGISTER ===============
@app.route("/admin/users")
def admin_users():

    if session.get("role") != "admin":
        return redirect("/user/login")

    con = db()
    users = con.execute("""
        SELECT id, first_name, last_name, username, email, role
        FROM users
        WHERE role = 'user'                
        ORDER BY id ASC
    """).fetchall()
    con.close()

    return render_template("admin_users.html", users=users)

# ============= ADMIN: LESSON MANAGEMENT ===============
#------------- ADD LESSON --------------
@app.route("/admin/add-lesson", methods=["GET", "POST"])
@admin_required
def add_lesson():
    if request.method == "POST":
        skill = request.form["skill"]
        language = request.form["language"]
        intro = request.form["intro"]
        video_url = request.form["video_url"]

        con = db()
        con.execute("""
            INSERT INTO lessons (skill_name, language, intro, video_url, created_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (skill, language, intro, video_url))
        con.commit()
        con.close()

        return redirect("/admin/lessons")

    return render_template("admin_add_lesson.html")

#--------- VIEW ADDED TABLE-----------
@app.route("/admin/lessons")
@admin_required
def admin_lessons():
    con = db()
    lessons = con.execute(
        "SELECT * FROM lessons ORDER BY created_at ASC"
    ).fetchall()
    con.close()

    return render_template("admin_lessons.html", lessons=lessons)


# ---------------- ADMIN DELETE LESSON ----------------
@app.route("/admin/lessons/delete/<int:lesson_id>")
@admin_required
def delete_lesson(lesson_id):
    con = db()
    con.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
    con.commit()
    con.close()

    flash("Lesson deleted successfully", "success")
    return redirect(url_for("admin_lessons"))

# ============== ADMIN EVENTS =================
#-------------- Add Events ----------------
@app.route("/admin/add-event", methods=["GET", "POST"])
@admin_required
def add_event():
    if request.method == "POST":
        con = db()

        # -------------------- Form values --------------------
        name = request.form["name"]
        date_str = request.form["date"]
        location = request.form["location"]
        description = request.form["description"]
        skill = request.form.get("skill") or None
        reg_start_str = request.form["registration_start"]
        reg_end_str = request.form["registration_end"]

        # -------------------- Validate dates --------------------
        try:
            event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            reg_start = datetime.strptime(reg_start_str, "%Y-%m-%d").date()
            reg_end = datetime.strptime(reg_end_str, "%Y-%m-%d").date()
            today = date.today()
        except ValueError:
            flash("Invalid date format.", "error")
            return redirect(request.url)

        # Registration logic validations
        if reg_end < reg_start:
            flash("Registration end date must be after start date.", "error")
            return redirect(request.url)

        if event_date < reg_start:
            flash("Event date should be on or after registration start date.", "error")
            return redirect(request.url)

        if reg_end < today:
            flash("Registration end date cannot be in the past.", "error")
            return redirect(request.url)

        # -------------------- Insert into DB --------------------
        con.execute("""
            INSERT INTO events
            (name, date, location, description, skill, registration_start, registration_end)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name, date_str, location, description, skill, reg_start_str, reg_end_str
        ))

        con.commit()
        con.close()

        flash("Event added successfully!", "success")
        return redirect(url_for("admin_events"))

    # -------------------- GET request --------------------
    return render_template("add_events.html")

#--------------- View Event Table ---------------
@app.route("/admin/events")
@admin_required
def admin_events():
    con = db()

    # 🔹 Get all events (for future use like filters)
    events = con.execute("""
        SELECT * FROM events
        ORDER BY date ASC
    """).fetchall()

    # 🔹 Get all registrations with event name
    registrations = con.execute("""
        SELECT r.*, e.name AS event_name
        FROM event_registrations r
        JOIN events e ON r.event_id = e.id
        ORDER BY r.created_at DESC
    """).fetchall()

    con.close()

    return render_template(
        "admin_events.html",
        registrations=registrations,
        events=events
    )

# ---------------- ADMIN REGISTRATION ACTION ----------------
@app.route("/admin/registration/<int:id>/<action>")
@admin_required
def registration_action(id, action):
    con = db()
    reg = con.execute(
        "SELECT * FROM event_registrations WHERE id=?", (id,)
    ).fetchone()

    if not reg:
        con.close()
        flash("Registration not found!", "error")
        return redirect(url_for("admin_events"))

    if action == "approve":
        con.execute(
            "UPDATE event_registrations SET status='Approved' WHERE id=?", (id,)
        )
        flash(f"Registration #{id} approved ✅", "success")
    elif action == "reject":
        con.execute(
            "UPDATE event_registrations SET status='Rejected' WHERE id=?", (id,)
        )
        flash(f"Registration #{id} rejected ❌", "error")
    else:
        flash("Invalid action!", "error")
        con.close()
        return redirect(url_for("admin_events"))

    con.commit()
    con.close()
    return redirect(url_for("admin_events"))

# ---------------- ADMIN: DELETE EVENT REGISTRATION ----------------
@app.route("/admin/registrations/delete/<int:reg_id>")
def delete_registration(reg_id):
    con = db()
    con.execute("DELETE FROM event_registrations WHERE id = ?", (reg_id,))
    con.commit()
    con.close()

    flash("Registration removed successfully", "success")
    return redirect("/admin/events")




# ======================= INIT DATABASE =======================
if __name__ == "__main__":
    con = db()

    con.execute("""
    CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'user'
    )""")

    con.execute("""
    INSERT OR IGNORE INTO users 
(id, first_name, last_name, username, email, password, role)
VALUES (1, 'Admin', 'User', 'admin', 'admin@email.com', 'admin123', 'admin')
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        location TEXT,
        description TEXT,
        skill TEXT,
        registration_start TEXT NOT NULL,
        registration_end TEXT NOT NULL
    )""")

    con.execute("""
    CREATE TABLE IF NOT EXISTS event_registrations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        phone TEXT,
        event INTEGER,
        status TEXT DEFAULT 'Pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")

    con.execute("""
    CREATE TABLE IF NOT EXISTS event_products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id INTEGER,
        user_email TEXT,
        product_name TEXT,
        category TEXT,
        price REAL,
        image TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    con.commit()
    con.close()
    app.run(debug=True)