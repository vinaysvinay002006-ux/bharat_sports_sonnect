from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)

import sqlite3
import uuid
import os
from datetime import date


# ==========================================
# 1. FLASK CONFIGURATION
# ==========================================

app = Flask(__name__)

app.secret_key = "bharat_sports_connect_secret_key"

DATABASE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "athletes.db"
)


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_db():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


# ==========================================
# 3. CREATE DATABASE TABLES
# ==========================================

def create_table():

    conn = get_db()

    # ATHLETE TABLE

    conn.execute("""
        CREATE TABLE IF NOT EXISTS athletes (
            athlete_id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            dob TEXT NOT NULL,
            gender TEXT NOT NULL,
            mobile TEXT NOT NULL,
            email TEXT,
            state TEXT NOT NULL,
            district TEXT NOT NULL,
            sport TEXT NOT NULL,
            event TEXT NOT NULL,
            experience INTEGER,
            playing_level TEXT,
            personal_best TEXT,
            support_required TEXT
        )
    """)

    # COACH TABLE

    conn.execute("""
        CREATE TABLE IF NOT EXISTS coaches (
            coach_id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            mobile TEXT NOT NULL,
            email TEXT,
            sport TEXT NOT NULL,
            experience INTEGER,
            qualification TEXT,
            state TEXT NOT NULL,
            district TEXT NOT NULL,
            availability TEXT,
            bio TEXT,
            verification_status TEXT DEFAULT 'Pending'
        )
    """)

    conn.commit()

    conn.close()


# ==========================================
# 4. HOME PAGE
# ==========================================

@app.route("/")
def home():

    if "athlete_id" in session:

        return redirect(url_for("dashboard"))

    return redirect(url_for("register"))


# ==========================================
# 5. ATHLETE REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if "athlete_id" in session:

        return redirect(url_for("dashboard"))

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        dob = request.form.get("dob", "")

        gender = request.form.get("gender", "")

        mobile = request.form.get(
            "mobile", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip()

        state = request.form.get("state", "")

        district = request.form.get(
            "district", ""
        ).strip()

        sport = request.form.get("sport", "")

        event = request.form.get(
            "event", ""
        ).strip()

        experience = request.form.get(
            "experience", "0"
        )

        playing_level = request.form.get(
            "playing_level", ""
        )

        personal_best = request.form.get(
            "personal_best", ""
        ).strip()

        support = request.form.getlist("support")

        # VALIDATION

        if not all([
            full_name, dob, gender, mobile,
            state, district, sport, event
        ]):

            flash("Please fill all required fields.")

            return redirect(url_for("register"))

        try:

            dob_date = date.fromisoformat(dob)

            age = (
                date.today() - dob_date
            ).days / 365.2425

            if dob_date >= date.today() or age > 100:

                raise ValueError()

            if len(mobile) != 10 or not mobile.isdigit():

                raise ValueError()

            if (
                not experience.isdigit()
                or int(experience) > 100
            ):

                raise ValueError()

        except ValueError:

            flash("Please enter valid registration details.")

            return redirect(url_for("register"))

        # GENERATE ATHLETE ID

        athlete_id = (
            "BSC-" + uuid.uuid4().hex[:8].upper()
        )

        conn = get_db()

        try:

            conn.execute("""
                INSERT INTO athletes VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                athlete_id,
                full_name,
                dob,
                gender,
                mobile,
                email,
                state,
                district,
                sport,
                event,
                int(experience),
                playing_level,
                personal_best,
                ", ".join(support)
            ))

            conn.commit()

        except sqlite3.Error:

            flash("Registration failed. Please try again.")

            return redirect(url_for("register"))

        finally:

            conn.close()

        # CREATE ATHLETE SESSION

        session.clear()

        session["athlete_id"] = athlete_id

        return redirect(url_for("dashboard"))

    return render_template("register.html")


# ==========================================
# 6. ATHLETE DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    if "athlete_id" not in session:

        flash("Please register or log in first.")

        return redirect(url_for("register"))

    athlete_id = session["athlete_id"]

    conn = get_db()

    athlete = conn.execute("""
        SELECT * FROM athletes
        WHERE athlete_id = ?
    """, (athlete_id,)).fetchone()

    conn.close()

    if athlete is None:

        session.clear()

        flash("Athlete profile not found.")

        return redirect(url_for("register"))

    # CALCULATE AGE

    dob = date.fromisoformat(athlete["dob"])

    today = date.today()

    age = today.year - dob.year - (
        (today.month, today.day)
        < (dob.month, dob.day)
    )

    # PROFILE COMPLETION

    fields = [
        "full_name",
        "dob",
        "gender",
        "mobile",
        "state",
        "district",
        "sport",
        "event",
        "experience",
        "playing_level",
        "personal_best"
    ]

    completed = sum(
        1 for field in fields
        if athlete[field] not in (None, "")
    )

    completion = round(
        (completed / len(fields)) * 100
    )

    # SUPPORT REQUIREMENTS

    support_list = [
        item.strip()
        for item in (
            athlete["support_required"] or ""
        ).split(",")
        if item.strip()
    ]

    return render_template(
        "dashboard.html",
        athlete=athlete,
        age=age,
        completion=completion,
        support_list=support_list
    )


# ==========================================
# 7. AI ATHLETE SUPPORT ENGINE
# ==========================================

def generate_support_recommendations(athlete):

    recommendations = []

    sport = athlete["sport"]

    district = athlete["district"]

    state = athlete["state"]

    level = athlete["playing_level"] or "Not specified"

    support = (
        athlete["support_required"] or ""
    ).lower()

    # COACHING SUPPORT

    if "coaching" in support:

        recommendations.append({

            "title": "Professional Coach Connect",

            "category": "Coaching",

            "icon": "👥",

            "priority": "High",

            "reason": f"You need coaching support for {sport}.",

            "action": (
                f"Find qualified {sport} coaches "
                f"in {district}, {state}."
            ),

            "next_step": "Find a suitable coach"

        })

    # FINANCIAL SUPPORT

    if (
        "financial assistance" in support
        or "scholarship" in support
    ):

        recommendations.append({

            "title": "Sports Financial Assistance",

            "category": "Financial Support",

            "icon": "💰",

            "priority": "High",

            "reason": "You indicated that you need financial support.",

            "action": (
                "Explore sports scholarships and "
                "sponsorship opportunities."
            ),

            "next_step": "Explore sports scholarships"

        })

    # FACILITY SUPPORT

    if "training facilities" in support:

        recommendations.append({

            "title": "Sports Facility Finder",

            "category": "Infrastructure",

            "icon": "📍",

            "priority": "High",

            "reason": f"You need training facilities for {sport}.",

            "action": (
                f"Find {sport} grounds and academies "
                f"in {district}, {state}."
            ),

            "next_step": "Find sports facilities"

        })

    # EQUIPMENT SUPPORT

    if "sports equipment" in support:

        recommendations.append({

            "title": "Sports Equipment Support",

            "category": "Equipment",

            "icon": "🎒",

            "priority": "Medium",

            "reason": "You need sports equipment assistance.",

            "action": (
                f"Explore equipment assistance programmes "
                f"for {sport}."
            ),

            "next_step": "Explore equipment support"

        })

    # MEDICAL SUPPORT

    if "medical support" in support:

        recommendations.append({

            "title": "Sports Medical Support",

            "category": "Healthcare",

            "icon": "🩺",

            "priority": "High",

            "reason": "You need sports medical support.",

            "action": (
                "Explore qualified sports doctors "
                "and physiotherapists."
            ),

            "next_step": "Explore medical support"

        })

    # COMPETITION SUPPORT

    recommendations.append({

        "title": "Competition Opportunities",

        "category": "Competitions",

        "icon": "🏆",

        "priority": "Medium",

        "reason": f"Your competition level is {level}.",

        "action": (
            f"Explore district, state and national "
            f"competitions for {sport}."
        ),

        "next_step": "Explore competitions"

    })

    # DEFAULT SUPPORT

    if not recommendations:

        recommendations.append({

            "title": "Explore Athlete Opportunities",

            "category": "General Support",

            "icon": "🎯",

            "priority": "Medium",

            "reason": "No specific support requirement selected.",

            "action": (
                "Explore coaching, scholarships, "
                "facilities and competitions."
            ),

            "next_step": "Explore opportunities"

        })

    return recommendations


# ==========================================
# 8. AI SUPPORT PAGE
# ==========================================

@app.route("/support")
def support():

    if "athlete_id" not in session:

        flash("Please register or log in first.")

        return redirect(url_for("register"))

    athlete_id = session["athlete_id"]

    conn = get_db()

    athlete = conn.execute("""
        SELECT * FROM athletes
        WHERE athlete_id = ?
    """, (athlete_id,)).fetchone()

    conn.close()

    if athlete is None:

        session.clear()

        return redirect(url_for("register"))

    recommendations = generate_support_recommendations(
        athlete
    )

    return render_template(
        "support.html",
        athlete=athlete,
        recommendations=recommendations
    )


# ==========================================
# 9. COACH REGISTRATION
# ==========================================

@app.route("/coach/register", methods=["GET", "POST"])
def coach_register():

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        mobile = request.form.get(
            "mobile", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip()

        sport = request.form.get(
            "sport", ""
        ).strip()

        experience = request.form.get(
            "experience", "0"
        )

        qualification = request.form.get(
            "qualification", ""
        ).strip()

        state = request.form.get(
            "state", ""
        ).strip()

        district = request.form.get(
            "district", ""
        ).strip()

        availability = request.form.get(
            "availability", ""
        )

        bio = request.form.get(
            "bio", ""
        ).strip()

        # VALIDATION

        if not all([
            full_name,
            mobile,
            sport,
            state,
            district
        ]):

            flash("Please fill all required coach details.")

            return redirect(url_for("coach_register"))

        if len(mobile) != 10 or not mobile.isdigit():

            flash("Enter a valid 10-digit mobile number.")

            return redirect(url_for("coach_register"))

        if (
            not experience.isdigit()
            or int(experience) > 60
        ):

            flash("Enter valid coaching experience.")

            return redirect(url_for("coach_register"))

        # GENERATE COACH ID

        coach_id = (
            "COACH-" + uuid.uuid4().hex[:8].upper()
        )

        conn = get_db()

        try:

            conn.execute("""
                INSERT INTO coaches (
                    coach_id,
                    full_name,
                    mobile,
                    email,
                    sport,
                    experience,
                    qualification,
                    state,
                    district,
                    availability,
                    bio
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                coach_id,
                full_name,
                mobile,
                email,
                sport,
                int(experience),
                qualification,
                state,
                district,
                availability,
                bio
            ))

            conn.commit()

        except sqlite3.Error:

            flash("Coach registration failed.")

            return redirect(url_for("coach_register"))

        finally:

            conn.close()

        return render_template(
            "coach_register.html",
            success=True,
            coach_id=coach_id,
            coach_name=full_name
        )

    return render_template(
        "coach_register.html",
        success=False
    )


# ==========================================
# 10. ATHLETE COACH FINDER
# ==========================================

@app.route("/coaches")
def coaches():

    if "athlete_id" not in session:

        flash("Please register or log in first.")

        return redirect(url_for("register"))

    conn = get_db()

    athlete = conn.execute("""
        SELECT sport, state, district
        FROM athletes
        WHERE athlete_id = ?
    """, (session["athlete_id"],)).fetchone()

    if athlete is None:

        conn.close()

        session.clear()

        return redirect(url_for("register"))

    # SEARCH FILTERS

    selected_sport = request.args.get(
        "sport", athlete["sport"]
    ).strip()

    selected_state = request.args.get(
        "state", athlete["state"]
    ).strip()

    selected_district = request.args.get(
        "district", athlete["district"]
    ).strip()

    # FIND MATCHING COACHES

    coach_list = conn.execute("""
        SELECT * FROM coaches
        WHERE LOWER(TRIM(sport)) = LOWER(TRIM(?))
        AND LOWER(TRIM(state)) = LOWER(TRIM(?))
        AND LOWER(TRIM(district)) = LOWER(TRIM(?))
        ORDER BY experience DESC
    """, (
        selected_sport,
        selected_state,
        selected_district
    )).fetchall()

    conn.close()

    return render_template(
        "coaches.html",
        coaches=coach_list,
        sport=selected_sport,
        state=selected_state,
        district=selected_district
    )


# ==========================================
# 11. LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    flash("You have successfully logged out.")

    return redirect(url_for("register"))


# ==========================================
# 12. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    create_table()

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )