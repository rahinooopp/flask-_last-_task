from flask import Flask, redirect, render_template, request, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Length

app = Flask(__name__, template_folder="templates")
app.config["SECRET_KEY"] = "mysecretkey"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
db = SQLAlchemy(app)
migrate = Migrate(app, db)


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50), nullable=False)
    company = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(50), nullable=False)


class RegisterForm(FlaskForm):
    username = StringField(
        "Username", validators=[DataRequired(), Length(min=2, max=20)]
    )
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign Up")


@app.route("/")
def Home():
    return render_template("home.html")


@app.route("/jobs")
def jobs():
    jobs = Job.query.all()
    return render_template("jobs.html", jobs=jobs)


@app.route("/create_jobs", methods=["POST", "GET"])
def create_jobs():
    if request.method == "POST":
        title = request.form.get("title")
        location = request.form.get("location")
        company = request.form.get("company")
        if title and location and company:
            job = Job(title=title, location=location, company=company)
            db.session.add(job)
            db.session.commit()
            return redirect(url_for("jobs"))
    return render_template("create_jobs.html")


@app.route("/register", methods=["POST", "GET"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        # Here you would typically save the user to database
        return redirect(url_for("Home"))
    return render_template("register.html", form=form)


@app.route("/api/jobs", methods=["GET"])
def get_jobs():
    jobs = Job.query.all()
    data = []
    for job in jobs:
        _jobs = {}
        _jobs["id"] = job.id
        _jobs["title"] = job.title
        _jobs["company"] = job.company
        _jobs["location"] = job.location
        data.append(_jobs)
    # return {"jobs": data}
    return jsonify({"jobs": data})


@app.route("/api/jobs/<id>", methods=["GET"])
def get_job(id):
    job = Job.query.get_or_404(id)
    data = {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
    }
    return jsonify(data)


@app.route("/api/jobs/update/<id>", methods=["PUT"])
def update_job(id):
    job = Job.query.get_or_404(id)
    if request.method == "PUT":
        data = request.get_json()
        job.title = data.get("title", job.title)
        job.company = data.get("company", job.company)
        job.location = data.get("location", job.location)
        db.session.commit()
        return jsonify({"message": "Job updated successfully"})


if __name__ == "__main__":
    app.run(debug=True)
