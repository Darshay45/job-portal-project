from flask import Flask, render_template, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

app.config['UPLOAD_FOLDER_RESUME'] = 'static/uploads/resume'
app.config['UPLOAD_FOLDER_PHOTO'] = 'static/uploads/photo'

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)

# ======================
# DATABASE MODELS
# ======================

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))

    skills = db.Column(db.String(200))
    experience = db.Column(db.String(200))

    resume = db.Column(db.String(200))
    photo = db.Column(db.String(200))


class Job(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    salary = db.Column(db.String(50))
    location = db.Column(db.String(100))
    company = db.Column(db.String(100))


class Application(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer)
    job_id = db.Column(db.Integer)

# ======================
# LOGIN MANAGER
# ======================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ======================
# HOME PAGE
# ======================

@app.route("/")
def home():

    jobs = Job.query.all()

    return render_template("index.html", jobs=jobs)

# ======================
# REGISTER USER
# ======================

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        skills = request.form["skills"]
        experience = request.form["experience"]

        resume = request.files["resume"]
        photo = request.files["photo"]

        resume_name = secure_filename(resume.filename)
        photo_name = secure_filename(photo.filename)

        resume.save(os.path.join(app.config['UPLOAD_FOLDER_RESUME'], resume_name))
        photo.save(os.path.join(app.config['UPLOAD_FOLDER_PHOTO'], photo_name))

        user = User(
            username=username,
            email=email,
            password=password,
            role=role,
            skills=skills,
            experience=experience,
            resume=resume_name,
            photo=photo_name
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")

# ======================
# LOGIN
# ======================

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            login_user(user)
            return redirect("/")

    return render_template("login.html")

# ======================
# PROFILE
# ======================

@app.route("/profile")
@login_required
def profile():

    return render_template("profile.html", user=current_user)

# ======================
# POST JOB
# ======================

@app.route("/post_job", methods=["GET","POST"])
@login_required
def post_job():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        salary = request.form["salary"]
        location = request.form["location"]
        company = request.form["company"]

        job = Job(
            title=title,
            description=description,
            salary=salary,
            location=location,
            company=company
        )

        db.session.add(job)
        db.session.commit()

        return redirect("/")

    return render_template("post_job.html")

# ======================
# APPLY JOB
# ======================

@app.route("/apply/<int:job_id>")
@login_required
def apply(job_id):

    application = Application(
        user_id=current_user.id,
        job_id=job_id
    )

    db.session.add(application)
    db.session.commit()

    return redirect("/")

# ======================
# SEARCH JOB
# ======================

@app.route("/search")
def search():

    location = request.args.get("location")
    company = request.args.get("company")

    jobs = Job.query

    if location:
        jobs = jobs.filter(Job.location.contains(location))

    if company:
        jobs = jobs.filter(Job.company.contains(company))

    jobs = jobs.all()

    return render_template("search.html", jobs=jobs)

# ======================
# EMPLOYER DASHBOARD
# ======================

@app.route("/employer_dashboard")
@login_required
def employer_dashboard():

    jobs = Job.query.filter_by(company=current_user.username).all()

    return render_template("employer_dashboard.html", jobs=jobs)

# ======================
# ADMIN PANEL
# ======================

@app.route("/admin")
@login_required
def admin():

    if current_user.role != "admin":
        return "Access Denied"

    users = User.query.all()
    jobs = Job.query.all()

    return render_template("admin_dashboard.html", users=users, jobs=jobs)

# ======================
# LOGOUT
# ======================

@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/")

# ======================
# SAMPLE JOBS
# ======================

def add_sample_jobs():

    if Job.query.count() == 0:

        jobs = [

        Job(title="Python Developer",description="Flask API development",salary="8 LPA",location="Mumbai",company="TCS"),
        Job(title="Data Analyst",description="Data analysis",salary="7 LPA",location="Pune",company="Infosys"),
        Job(title="Web Developer",description="Full stack web apps",salary="6 LPA",location="Bangalore",company="Wipro"),
        Job(title="Software Engineer",description="Backend systems",salary="9 LPA",location="Hyderabad",company="Accenture"),
        Job(title="Machine Learning Engineer",description="ML models",salary="12 LPA",location="Delhi",company="Google"),
        Job(title="Backend Developer",description="REST APIs",salary="8 LPA",location="Chennai",company="Amazon"),
        Job(title="Frontend Developer",description="React apps",salary="7 LPA",location="Mumbai",company="Flipkart"),
        Job(title="DevOps Engineer",description="CI/CD pipelines",salary="10 LPA",location="Pune",company="IBM"),
        Job(title="QA Engineer",description="Software testing",salary="6 LPA",location="Bangalore",company="Capgemini"),
        Job(title="Cloud Engineer",description="AWS infrastructure",salary="11 LPA",location="Hyderabad",company="Microsoft")

        ]

        db.session.bulk_save_objects(jobs)
        db.session.commit()

# ======================
# RUN APP
# ======================

if __name__ == "__main__":

    with app.app_context():
        db.create_all()
        add_sample_jobs()

    app.run(debug=True)