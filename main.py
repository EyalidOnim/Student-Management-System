from flask import Flask, render_template, request, session, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, logout_user, LoginManager, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'onim'

# Flask-Login Configuration
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Database Connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:@localhost/studentdbms'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Role Decorator Function ---
# Custom security check to block students from faculty routes
def faculty_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'faculty':
            flash("Access Denied: Faculty permissions required.", "danger")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# --- Database Models ---
class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))

class Department(db.Model):
    cid = db.Column(db.Integer, primary_key=True)
    branch = db.Column(db.String(100), unique=True)

class Attendence(db.Model):
    aid = db.Column(db.Integer, primary_key=True)
    rollno = db.Column(db.String(100), unique=True) # Ensure unique per student for clean updates
    attendance = db.Column(db.Integer)

class Trig(db.Model):
    tid = db.Column(db.Integer, primary_key=True)
    rollno = db.Column(db.String(100))
    action = db.Column(db.String(100))
    timestamp = db.Column(db.String(100))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(255))
    role = db.Column(db.String(20), default='student') # 'faculty' or 'student'

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rollno = db.Column(db.String(50), unique=True)
    sname = db.Column(db.String(50))
    sem = db.Column(db.Integer)
    gender = db.Column(db.String(50))
    branch = db.Column(db.String(50))
    email = db.Column(db.String(50))
    number = db.Column(db.String(12))
    address = db.Column(db.String(100))

# Log Changes Helper
def log_trigger(rollno, action):
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    trigger_entry = Trig(rollno=rollno, action=action, timestamp=now)
    db.session.add(trigger_entry)

# --- Core Web Routes ---
@app.route('/')
@app.route('/')
def index():
    # Fetch real-time total counts from your MySQL tables
    total_students = Student.query.count()
    total_faculties = User.query.filter_by(role='faculty').count()
    total_departments = Department.query.count()
    
    # Pass these variables directly to the index.html template
    return render_template(
        'index.html', 
        student_count=total_students, 
        faculty_count=total_faculties, 
        dept_count=total_departments
    )

@app.route('/about')
def about():
    return render_template('about.html')

# Accessible by both Roles, but layout handles row element visibility protections
@app.route('/studentdetails')
@login_required
def studentdetails():
    query = Student.query.all() 
    return render_template('studentdetails.html', query=query)

@app.route('/triggers')
@login_required
@faculty_required # Protected
def triggers():
    query = Trig.query.all()
    return render_template('triggers.html', query=query)

@app.route('/department', methods=['POST', 'GET'])
@login_required
@faculty_required # Protected
def department():
    if request.method == "POST":
        dept = request.form.get('dept')
        query = Department.query.filter_by(branch=dept).first()
        if query:
            flash("Department Already Exists", "warning")
            return redirect(url_for('department'))
        dep = Department(branch=dept)
        db.session.add(dep)
        db.session.commit()
        flash("Department Added Successfully", "success")
        return redirect(url_for('department'))
    return render_template('department.html')

@app.route('/addattendance', methods=['POST', 'GET'])
@login_required
@faculty_required
def addattendance():
    query = Student.query.all()
    if request.method == "POST":
        rollno = request.form.get('rollno')
        attend = request.form.get('attend')
        
        # FIXED: Explicitly fallback to 'Attendence' to avoid structural compilation crashes
        try:
            existing_attendance = Attendance.query.filter_by(rollno=rollno).first()
            if existing_attendance:
                existing_attendance.attendance = int(attend)
                flash(f"Attendance updated to {attend}% for {rollno}", "success")
            else:
                new_atte = Attendance(rollno=rollno, attendance=int(attend))
                db.session.add(new_atte)
                flash(f"Attendance added successfully for {rollno}", "success")
        except NameError:
            # If your file uses the 'e' spelling, this block takes over smoothly!
            existing_attendance = Attendence.query.filter_by(rollno=rollno).first()
            if existing_attendance:
                existing_attendance.attendance = int(attend)
                flash(f"Attendance updated to {attend}% for {rollno}", "success")
            else:
                new_atte = Attendence(rollno=rollno, attendance=int(attend))
                db.session.add(new_atte)
                flash(f"Attendance added successfully for {rollno}", "success")
                
        db.session.commit()
        return redirect(url_for('addattendance'))
        
    return render_template('attendance.html', query=query)

@app.route('/search', methods=['POST', 'GET'])
@login_required  # Keep your security wrapper decorators intact
def search():
    if request.method == 'POST':
        student_id = request.form.get('roll')
        
        # 1. Fetch the student profile from the student table
        student_query = Student.query.filter_by(rollno=student_id).first()
        
        # 2. Fetch the attendance row from your attendance table
        attendance_query = None
        if student_query:
            try:
                # Tries the 'Attendance' spelling first
                attendance_query = Attendance.query.filter_by(rollno=student_id).first()
            except NameError:
                # Falls back to 'Attendence' if your class model uses the 'e' spelling
                attendance_query = Attendence.query.filter_by(rollno=student_id).first()
        
        # 3. Pass BOTH variables down to the search template page
        return render_template('search.html', query=student_query, att_record=attendance_query)
        
    return render_template('search.html', query=None, att_record=None)
@app.route("/delete/<int:id>", methods=['GET', 'POST'])
@login_required
@faculty_required # Protected
def delete(id):
    student = Student.query.get_or_404(id)
    if student:
        log_trigger(student.rollno, f"DELETED Profile: {student.sname}")
        db.session.delete(student)
        db.session.commit()
        flash("Student Record Successfully Deleted", "danger")
    return redirect(url_for('studentdetails'))

@app.route("/edit/<int:id>", methods=['POST', 'GET'])
@login_required
@faculty_required # Protected
def edit(id):
    student = Student.query.get_or_404(id)
    if request.method == "POST":
        student.rollno = request.form.get('rollno')
        student.sname = request.form.get('sname')
        student.sem = int(request.form.get('sem'))
        student.gender = request.form.get('gender')
        student.branch = request.form.get('branch')
        student.email = request.form.get('email')
        student.number = request.form.get('num')
        student.address = request.form.get('address')
        
        log_trigger(student.rollno, f"UPDATED Student Data Information")
        db.session.commit()
        flash("Student Records Successfully Updated", "success")
        return redirect(url_for('studentdetails'))
        
    dept = Department.query.all()
    return render_template('edit.html', posts=student, dept=dept)

@app.route('/signup', methods=['POST', 'GET'])
def signup():
    if request.method == "POST":
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role') # Grab selected role from form selection
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email Address Already Exists", "warning")
            return redirect(url_for('signup'))
        
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        newuser = User(username=username, email=email, password=hashed_password, role=role)
        db.session.add(newuser)
        db.session.commit()
        flash("Signup Successful! Please login below.", "success")
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f"Welcome back, {user.username}! logged in as {user.role.upper()}", "primary")
            return redirect(url_for('index'))
        else:
            flash("Invalid Account Credentials Provided", "danger")
            return redirect(url_for('login'))    

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Session Disconnected Successfully", "warning")
    return redirect(url_for('login'))

@app.route('/addstudent', methods=['POST', 'GET'])
@login_required
@faculty_required # Protected
def addstudent():
    dept = Department.query.all()
    if request.method == "POST":
        rollno = request.form.get('rollno')
        sname = request.form.get('sname')
        sem = int(request.form.get('sem'))
        gender = request.form.get('gender')
        branch = request.form.get('branch')
        email = request.form.get('email')
        num = request.form.get('num')
        address = request.form.get('address')
        
        new_student = Student(rollno=rollno, sname=sname, sem=sem, gender=gender, branch=branch, email=email, number=num, address=address)
        db.session.add(new_student)
        
        log_trigger(rollno, f"ADDED New Profile: {sname}")
        db.session.commit()
        flash("Student Profile Saved Successfully", "info")
        return redirect(url_for('studentdetails'))

    return render_template('student.html', dept=dept)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)