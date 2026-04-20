from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)

# Needed for login session
app.secret_key = "library_secret_key"


# -----------------------------
# Create Database
# -----------------------------
def init_db():

    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            profile_image TEXT DEFAULT 'default_avatar.png'
        )
    """)

    conn.commit()
    conn.close()


init_db()


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# Register Page
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )

            conn.commit()

            message = "User Registered Successfully"

        except:
            message = "Email already registered"

        conn.close()

        return render_template("register.html", message=message)

    return render_template("register.html")


# -----------------------------
# Login Page
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            session["user"] = email

            return redirect(url_for("semester"))

        else:

            return render_template(
                "login.html",
                message="Invalid Email or Password"
            )

    return render_template("login.html")


# -----------------------------
# Forgot Password (with OTP)
# -----------------------------
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    import random
    
    if request.method == "POST":
        action = request.form.get("action")
        
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()

        if action == "send_otp":
            email = request.form.get("email")
            # Check if user exists
            cursor.execute("SELECT * FROM users WHERE email=?", (email,))
            user = cursor.fetchone()
            
            if user:
                # Generate a 6-digit OTP
                otp = str(random.randint(100000, 999999))
                session['reset_otp'] = otp
                session['reset_email'] = email
                conn.close()
                # For demo purposes, we will display the OTP in the message.
                # In a real app, you would send this via email using smtplib.
                return render_template("forgot_password.html", step="verify", message=f"OTP sent successfully! (Demo Mode: Your OTP is {otp})", success=True)
            else:
                conn.close()
                return render_template("forgot_password.html", step="email", message="Email address not found in our records.")

        elif action == "verify_otp":
            entered_otp = request.form.get("otp")
            new_password = request.form.get("new_password")
            
            if entered_otp == session.get('reset_otp'):
                email = session.get('reset_email')
                # Update password
                cursor.execute("UPDATE users SET password=? WHERE email=?", (new_password, email))
                conn.commit()
                conn.close()
                
                # Clear reset session variables
                session.pop('reset_otp', None)
                session.pop('reset_email', None)
                
                return render_template("login.html", message="Password reset successfully! You can now login.", success=True)
            else:
                conn.close()
                return render_template("forgot_password.html", step="verify", message="Invalid OTP. Please try again.")

    return render_template("forgot_password.html", step="email")




# -----------------------------
# Logout
# -----------------------------
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect(url_for("home"))


# -----------------------------
# Semester Page
# -----------------------------
@app.route("/semester", methods=["GET", "POST"])
def semester():

    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        semester = request.form.get("semester")

        subjects = {

            "Semester 1": [
                "Mathematics-1",
                "Physics",
                "Basic Electrical Engineering",
                "Engineering Graphics",
                "Environmental Science"
            ],

            "Semester 2": [
                "Mathematics-2",
                "Chemistry",
                "Programming in C",
                "Basic Electronics",
                "Workshop Practice"
            ],

            "Semester 3": [
                "Data Structures",
                "Digital Electronics",
                "Object Oriented Programming",
                "Discrete Mathematics",
                "Computer Organization"
            ],

            "Semester 4": [
                "Database Management System",
                "Operating System",
                "Computer Networks",
                "Software Engineering",
                "Theory of Computation"
            ],

            "Semester 5": [
                "Web Technology",
                "Microprocessor",
                "System Programming",
                "Information Security",
                "Compiler Design"
            ],

            "Semester 6": [
                "Machine Learning",
                "Cloud Computing",
                "Artificial Intelligence",
                "Mobile Computing",
                "Big Data"
            ],

            "Semester 7": [
                "Internet of Things",
                "Data Mining",
                "Cyber Security",
                "Project Phase-1",
                "Elective Subject"
            ],

            "Semester 8": [
                "Project Phase-2",
                "Internship",
                "Seminar",
                "Advanced Computing",
                "Professional Ethics"
            ]
        }

        # Helper to assign relevant academic images based on subject name
        def get_subject_image(name):
            n = name.lower()
            if "math" in n or "discrete" in n or "computation" in n:
                return "https://images.unsplash.com/photo-1509228468518-180dd4864904?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "physic" in n:
                return "https://images.unsplash.com/photo-1636466497217-26a8cbeaf0aa?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "chem" in n or "science" in n:
                return "https://images.unsplash.com/photo-1532094349884-543bc11b234d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "program" in n or "software" in n or "web" in n or "computing" in n or "object oriented" in n:
                return "https://images.unsplash.com/photo-1555066931-4365d14bab8c?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "data" in n or "database" in n:
                return "https://images.unsplash.com/photo-1551288049-bebda4e38f71?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "electric" in n or "electronic" in n or "microprocessor" in n or "iot" in n or "hardware" in n or "organization" in n:
                return "https://images.unsplash.com/photo-1518770660439-4636190af475?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "graphic" in n or "design" in n or "workshop" in n:
                return "https://images.unsplash.com/photo-1503387762-592deb58ef4e?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "environment" in n:
                return "https://images.unsplash.com/photo-1497436072909-60f360e1d4b1?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            elif "machine learning" in n or "artificial" in n or "network" in n or "security" in n:
                return "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"
            else:
                return "https://images.unsplash.com/photo-1456406644174-8ddd4cd52a06?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80"

        selected_subjects = subjects.get(semester, [])
        
        # Check if PDF exists for each subject
        subjects_data = []
        for sub in selected_subjects:
            pdf_filename = secure_filename(f"{sub}.pdf")
            pdf_path = os.path.join(app.root_path, 'static', 'pdfs', pdf_filename)
            pdf_exists = os.path.exists(pdf_path)
            
            subjects_data.append({
                "name": sub, 
                "image": get_subject_image(sub),
                "pdf_exists": pdf_exists,
                "pdf_filename": pdf_filename
            })

        return render_template(
            "books.html",
            semester=semester,
            subjects=subjects_data
        )

    return render_template("semester.html")


# -----------------------------
# Upload PDF Route
# -----------------------------
@app.route("/upload-pdf", methods=["POST"])
def upload_pdf():
    if "user" not in session:
        return redirect(url_for("login"))
        
    subject_name = request.form.get("subject_name")
    semester = request.form.get("semester")
    
    if 'pdf_file' in request.files:
        file = request.files['pdf_file']
        if file and file.filename.endswith('.pdf'):
            filename = secure_filename(f"{subject_name}.pdf")
            pdfs_dir = os.path.join(app.root_path, 'static', 'pdfs')
            if not os.path.exists(pdfs_dir):
                os.makedirs(pdfs_dir)
            
            file_path = os.path.join(pdfs_dir, filename)
            file.save(file_path)
            
    # Redirect back to the semester page (simulate POST request to reload subjects)
    # Using a 307 redirect preserves the POST data so it automatically loads the right semester
    return redirect(url_for("semester"), code=307)


# -----------------------------
# Profile Page
# -----------------------------
import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'static/uploads/profile_pics'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user" not in session:
        return redirect(url_for("login"))

    email = session["user"]
    message = None
    success = False

    if request.method == "POST":
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(f"{email.split('@')[0]}_{file.filename}")
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                
                # Update DB
                conn = sqlite3.connect("library.db")
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET profile_image=? WHERE email=?", (filename, email))
                conn.commit()
                conn.close()
                message = "Profile image updated successfully!"
                success = True
            else:
                message = "Invalid file type. Please upload a PNG, JPG, or JPEG."

    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    # Check if profile_image column exists in case DB wasn't fully recreated
    try:
        cursor.execute("SELECT name, email, profile_image FROM users WHERE email=?", (email,))
        user_data = cursor.fetchone()
        user_dict = {"name": user_data[0], "email": user_data[1], "profile_image": user_data[2] if user_data[2] else 'default_avatar.png'}
    except sqlite3.OperationalError:
        # Fallback if column doesn't exist
        cursor.execute("SELECT name, email FROM users WHERE email=?", (email,))
        user_data = cursor.fetchone()
        user_dict = {"name": user_data[0], "email": user_data[1], "profile_image": 'default_avatar.png'}
    
    conn.close()

    if user_data:
        return render_template("profile.html", user=user_dict, message=message, success=success)
    
    return redirect(url_for("login"))



# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)