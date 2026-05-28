from apscheduler.schedulers.background import BackgroundScheduler
from datetime import timedelta
from flask import Flask, render_template, request, redirect, session, url_for, flash

from flask_mail import Mail, Message
import random

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
from werkzeug.utils import secure_filename
# import time
# filename = str(int(time.time())) + "_" + secure_filename(file.filename)
from datetime import datetime
import pytz
IST = pytz.timezone('Asia/Kolkata')

def ist_now():
    return datetime.now(IST)



app = Flask(__name__)
app.secret_key = "stayconnect_secret"

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
app.config['MAIL_USERNAME'] = 'stayconnect.all@gmail.com'
app.config['MAIL_PASSWORD'] = 'rjbz ufuv afgz tjsg'
app.config['MAIL_DEFAULT_SENDER'] = 'stayconnect.all@gmail.com'
mail = Mail(app)
otp_store = {}

# ================= AUTO CLEANUP =================
def auto_cleanup():
    with app.app_context():
        now = datetime.now()

        cutoff_6m = now - timedelta(days=180)  

        # Announcements — 6 mahine baad
        Announcement.query.filter(Announcement.created_at < cutoff_6m).delete()

        # Notices — 6 mahine baad
        Notice.query.filter(Notice.date < cutoff_6m).delete()

        # Resolved Complaints — 1 mahine baad
        cutoff_1m = now - timedelta(days=30)
        Complaint.query.filter(
            Complaint.status == "Resolved",
            Complaint.date < cutoff_1m
        ).delete()

        # Resources — 6 mahine unused
        Resource.query.filter(Resource.date < cutoff_6m).delete()

        db.session.commit()
        print("✅ Auto cleanup done!")

scheduler = BackgroundScheduler()
scheduler.add_job(auto_cleanup, 'interval', days=1)  
scheduler.start()

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ================= DATABASE MODELS =================
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg','gif', 'pdf', 'docx'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

RESOURCE_FOLDER = 'static/resources'
app.config['RESOURCE_FOLDER'] = RESOURCE_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20))
    phone = db.Column(db.String(15))
    email = db.Column(db.String(100), unique=True)
    child_username = db.Column(db.String(50), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student = db.Column(db.String(100))
    category = db.Column(db.String(50))
    description = db.Column(db.String(300))
    image = db.Column(db.String(200))   # 👈 NEW
    status = db.Column(db.String(20), default="Pending")
    date = db.Column(db.DateTime, default=datetime.utcnow)

class ComplaintReply(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaint.id'), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    sender = db.Column(db.String(100))
    role = db.Column(db.String(20))
    date = db.Column(db.DateTime, default=ist_now)

class Notice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50))
    attachment = db.Column(db.String(200))  # ✅ ADD THIS
    date = db.Column(db.DateTime, default=ist_now)

class Emergency(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(50))
    contact = db.Column(db.String(20))

class Resource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    filename = db.Column(db.String(200))
    uploaded_by = db.Column(db.String(100))
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Rule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(500))
    date = db.Column(db.DateTime, default=datetime.utcnow)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    roll_no = db.Column(db.String(50), unique=True)
    branch = db.Column(db.String(50))
    year = db.Column(db.String(10))
    hostel = db.Column(db.String(50))
    room = db.Column(db.String(20))
    phone = db.Column(db.String(15))

class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=ist_now)


class EntryExit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(50), nullable=False)
    student_name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(10), nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    date = db.Column(db.DateTime, default=ist_now)
    student_username = db.Column(db.String(50), nullable=True)

class ParentQuery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    parent_name = db.Column(db.String(100))
    subject = db.Column(db.String(200))
    message = db.Column(db.Text)
    reply = db.Column(db.Text)
    date = db.Column(db.DateTime, default=ist_now)

class Parent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    
    # 🔥 YEH COLUMN ADD KARO: Bachhe ke username ko save karne ke liye
    child_username = db.Column(db.String(50), nullable=True)

# ================= AUTH =================
@app.route('/announcements')
def announcements():
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template(
        'announcements.html',
        announcements=announcements,
        role=session.get('role')   # ✅ PASS ROLE
    )

@app.route('/add_announcement', methods=['POST'])
def add_announcement():
    if session.get('role') != "Admin":
        return redirect('/dashboard')

    ann = Announcement(
        title=request.form['title'],
        message=request.form['message']
    )
    db.session.add(ann)
    db.session.commit()

    return redirect('/announcements')

@app.route('/edit_announcement/<int:id>', methods=['GET', 'POST'])
def edit_announcement(id):
    if session.get('role') != 'Admin':
        return redirect(url_for('announcements'))

    announcement = Announcement.query.get_or_404(id)

    if request.method == 'POST':
        announcement.title = request.form['title']
        announcement.message = request.form['message']
        db.session.commit()
        return redirect(url_for('announcements'))

    return render_template('edit_announcement.html', announcement=announcement)

@app.route('/students')
def students_page():
    role = session.get('role')
    
    # 🔥 Ab bina kisi filter ke, saare students ka data nikalenge
    all_students = Student.query.all()
    
    return render_template(
        "students.html",
        students=all_students,  # ✅ Sabko saare records milenge
        role=role
    )

@app.route('/add_student', methods=['POST'])
def add_student():
    if session.get('role') != "Admin":
        return redirect('/students')

    s = Student(
        name=request.form['name'],
        roll_no=request.form['roll_no'],
        branch=request.form['branch'],
        year=request.form['year'],
        hostel=request.form['hostel'],
        room=request.form['room'],
        phone=request.form['phone']
    )
    db.session.add(s)
    db.session.commit()
    return redirect('/students')
@app.route('/delete_student/<int:id>')
def delete_student(id):
    if session.get('role') != "Admin":
        return redirect('/students')

    s = Student.query.get(id)
    if s:
        db.session.delete(s)
        db.session.commit()
    return redirect('/students')

@app.route('/')
def login_page():
    return render_template("login.html")

@app.route('/resources')
def resources_page():
    return render_template(
        "resources.html",
        resources=Resource.query.order_by(Resource.date.desc()).all(),
        role=session.get('role'),
        user=session.get('name')
    )

@app.route('/upload_resource', methods=['POST'])
def upload_resource():
    if session.get('role') != "Student":
        return redirect('/resources')

    file = request.files['file']
    if file and file.filename != "":
        filename = secure_filename(file.filename)

        # 🔥 ENSURE FOLDER EXISTS
        os.makedirs(app.config['RESOURCE_FOLDER'], exist_ok=True)

        path = os.path.join(app.config['RESOURCE_FOLDER'], filename)
        file.save(path)

        res = Resource(
            title=request.form['title'],
            filename=filename,
            uploaded_by=session.get('name')
        )
        db.session.add(res)
        db.session.commit()

    return redirect('/resources')

@app.route('/rules')
def rules_page():
    return render_template(
        "rules.html",
        rules=Rule.query.all(),
        role=session.get('role')
    )
@app.route('/add_rule', methods=['POST'])
def add_rule():
    if session.get('role') == "Admin":
        rule = Rule(content=request.form['content'])
        db.session.add(rule)
        db.session.commit()
    return redirect('/rules')

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    email = request.form['email']
    role = request.form['role']
    # 📁 Form se child_username uthao (Jo humne HTML mein naya input banaya tha)
    child_username = request.form.get('child_username', '') 

    if role == "Admin":
        return render_template("register.html", error="Admin accounts are managed separately.")

    if User.query.filter_by(username=username).first():
        return render_template("register.html", error="Username already taken.")

    if User.query.filter_by(email=email).first():
        return render_template("register.html", error="Email already registered.")

    otp = str(random.randint(100000, 999999))
    otp_store[email] = {
        'otp': otp,
        'data': {
            'name': request.form['name'],
            'username': username,
            'email': email,
            'password': generate_password_hash(request.form['password']),
            'role': role,
            'phone': '',
            # 🔥 VVIP LINE: Bache ka username temporary store mein daal diya
            'child_username': child_username if role == "Parent" else '' 
        }
    }

    msg = Message('StayConnect - Email Verification OTP', recipients=[email])
    msg.body = f'Your OTP is: {otp}\n\nValid for 10 minutes.'
    mail.send(msg)

    session['pending_email'] = email
    return render_template("verify_otp.html", email=email)

@app.route('/login', methods=['POST'])
def login():
    user = User.query.filter_by(username=request.form['username']).first()

    if user and check_password_hash(user.password, request.form['password']):
        session.clear()
        session['username'] = user.username
        session['name'] = user.name
        session['role'] = user.role
        
        # 🔥 VVIP LOGIC: Agar Parent login hua hai, toh bache ka username session mein daalo
        if user.role == "Parent":
            # Agar tumhari User table mein model property 'child_username' hai:
            session['child_username'] = user.child_username 
            
        return redirect('/dashboard')

    return render_template("login.html", error="Invalid username or password. Please try again.")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/register_page')
def register_page():
    return render_template("register.html")

@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    email = session.get('pending_email')
    entered_otp = request.form['otp']

    if not email or email not in otp_store:
        return render_template("verify_otp.html", email=email, error="OTP expired. Please register again.")

    if otp_store[email]['otp'] != entered_otp:
        return render_template("verify_otp.html", email=email, error="Invalid OTP. Please try again.")

    data = otp_store[email]['data']
    user = User(
        name=data['name'],
        username=data['username'],
        email=data['email'],
        password=data['password'],
        role=data['role'],
        phone=data['phone'],
        child_username=data.get('child_username', '')
    )
    db.session.add(user)
    db.session.commit()
    del otp_store[email]

    return render_template("login.html", success="Account verified! Please sign in.")


@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        user = User.query.filter_by(email=email).first()

        if not user:
            return render_template("forgot_password.html", error="No account found with this email.")

        otp = str(random.randint(100000, 999999))
        otp_store[email] = {'otp': otp, 'type': 'reset'}

        msg = Message('StayConnect - Password Reset OTP', recipients=[email])
        msg.body = f'Your password reset OTP is: {otp}\n\nValid for 10 minutes.'
        mail.send(msg)

        session['reset_email'] = email
        return render_template("reset_otp.html", email=email)

    return render_template("forgot_password.html")


@app.route('/verify_reset_otp', methods=['POST'])
def verify_reset_otp():
    email = session.get('reset_email')
    entered_otp = request.form['otp']

    if not email or email not in otp_store:
        return render_template("reset_otp.html", email=email, error="OTP expired. Try again.")

    if otp_store[email]['otp'] != entered_otp:
        return render_template("reset_otp.html", email=email, error="Invalid OTP. Try again.")

    session['verified_reset_email'] = email
    del otp_store[email]
    return render_template("new_password.html")


@app.route('/reset_password', methods=['POST'])
def reset_password():
    email = session.get('verified_reset_email')
    if not email:
        return redirect('/')

    new_password = request.form['password']
    confirm = request.form['confirm_password']

    if new_password != confirm:
        return render_template("new_password.html", error="Passwords do not match.")

    user = User.query.filter_by(email=email).first()
    user.password = generate_password_hash(new_password)
    db.session.commit()

    return render_template("login.html", success="Password reset successful! Please sign in.")

# ================= DASHBOARD =================

@app.route('/dashboard')
def dashboard():
    if not session.get('role'):
        return redirect('/')

    return render_template(
        "dashboard.html",
        user=session.get('name', 'User'),
        role=session.get('role'),
        complaints=Complaint.query.order_by(Complaint.date.desc()).all(),
notices=Notice.query.order_by(Notice.date.desc()).all()
    )

# ================= COMPLAINTS =================

@app.route('/complaints')
def complaints_page():
    complaints = Complaint.query.order_by(Complaint.date.desc()).all()
    replies = ComplaintReply.query.all()
    return render_template(
        "complaints.html",
        complaints=complaints,
        replies=replies,
        role=session.get('role')
    )

@app.route('/add_complaint', methods=['POST'])
def add_complaint():
    if session.get('role') != "Student":
        return redirect('/complaints')

    image_filename = None

    # 🔥 FILE HANDLING
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != "":
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            filename = secure_filename(file.filename)
            image_filename = filename
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    complaint = Complaint(
        student=session.get('name'),
        category=request.form['category'],
        description=request.form['description'],
        image=image_filename
    )

    db.session.add(complaint)
    db.session.commit()

    return redirect('/complaints')

@app.route('/reply_complaint/<int:complaint_id>', methods=['POST'])
def reply_complaint(complaint_id):
    if not session.get('role'):
        return redirect('/')
    
    reply = ComplaintReply(
        complaint_id=complaint_id,
        message=request.form['message'],
        sender=session.get('name'),
        role=session.get('role')
    )
    db.session.add(reply)
    db.session.commit()
    return redirect('/complaints')

# ================= NOTICES =================
@app.route('/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):
    # Only admin can change status
    if session.get('role') != "Admin":
        return redirect('/complaints')

    complaint = Complaint.query.get(complaint_id)
    if complaint:
        complaint.status = request.form['status']
        db.session.commit()

    return redirect('/complaints')

@app.route('/notices')
def notices_page():
    return render_template(
        "notices.html",
        notices=Notice.query.order_by(Notice.date.desc()).all(),
        role=session['role']
    )

@app.route('/add_notice', methods=['POST'])
def add_notice():
    if session.get('role') != 'Admin':
        return redirect('/notices')

    title = request.form['title']
    description = request.form['description']
    category = request.form.get('category', 'General') 

    file = request.files.get('attachment')
    filename = None

    if file and file.filename != '':
        from werkzeug.utils import secure_filename
        import os
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    # 🔥 Badlaav Yahan Hai: Hum forcefully date aur time database mein bhej rahe hain
    notice = Notice(
        title=title,
        description=description,
        category=category,
        attachment=filename,
        date=ist_now() # Agar ist_now() use karte ho toh wo, nahi toh datetime.utcnow() likho
    )

    db.session.add(notice)
    db.session.commit()

    return redirect('/notices')

# ================= ENTRY / EXIT =================

@app.route('/entry_exit')
def entry_exit():
    if 'role' not in session:
        return redirect('/login')
        
    role = session.get('role')

    # 1. ADMIN: Sab kuch dekh sakta hai
    if role == "Admin":
        logs = EntryExit.query.order_by(EntryExit.date.desc()).all()
    
    # 2. STUDENT: Sirf apna khud ka log dekhega
    elif role == "Student":
        current_student_username = session.get('username') 
        logs = EntryExit.query.filter_by(student_username=current_student_username).order_by(EntryExit.date.desc()).all()
    
    # 3. PARENT: Sirf apne bache ka log dekhega
    elif role == "Parent":
        bache_ka_username = session.get('child_username')
        logs = EntryExit.query.filter_by(student_username=bache_ka_username).order_by(EntryExit.date.desc()).all()
    
    else:
        logs = []

    return render_template('entry_exit.html', logs=logs, role=role)

@app.route('/admin_add_entry_exit', methods=['POST'])
def admin_add_entry_exit():
    student_id = request.form['student_id']
    student_name = request.form['student_name']
    type = request.form['type']
    reason = request.form['reason']

    student_user = User.query.filter_by(name=student_name, role="Student").first()
    username_to_save = student_user.username if student_user else None

    log = EntryExit(
        student_id=student_id,
        student_name=student_name,
        type=type,
        reason=reason,
        student_username=username_to_save
    )

    db.session.add(log)
    db.session.commit()
    return redirect(url_for('entry_exit'))

@app.route('/update_entry_exit/<int:id>', methods=['POST'])
def update_entry_exit(id):
    if session.get('role') != "Admin":
        return redirect('/entry_exit')

    log = EntryExit.query.get(id)
    if log:
        # Form se aane wali saari fields ko update karo
        log.student_id = request.form['student_id']
        log.student_name = request.form['student_name']
        log.type = request.form['type']
        log.reason = request.form['reason']
        
        # Agar naam badla ho toh username bhi upar wale logic se fetch karlo
        student_user = User.query.filter_by(name=request.form['student_name'], role="Student").first()
        log.student_username = student_user.username if student_user else None
        
        db.session.commit()

    return redirect('/entry_exit')


# ================= EMERGENCY =================

@app.route('/emergency')
def emergency_page():
    return render_template(
        "emergency.html",
        contacts=Emergency.query.all(),
        role=session.get('role')
    )

@app.route('/add_emergency', methods=['POST'])
def add_emergency():
    if session.get('role') != 'Admin':
        return redirect('/emergency')
    e = Emergency(
        title=request.form['title'],
        contact=request.form['contact']
    )
    db.session.add(e)
    db.session.commit()
    return redirect('/emergency')

@app.route('/delete_emergency/<int:id>')
def delete_emergency(id):
    if session.get('role') != 'Admin':
        return redirect('/emergency')
    e = Emergency.query.get(id)
    if e:
        db.session.delete(e)
        db.session.commit()
    return redirect('/emergency')

# Notice delete
@app.route('/delete_notice/<int:id>')
def delete_notice(id):
    if session.get('role') != 'Admin':
        return redirect('/notices')
    n = Notice.query.get(id)
    if n:
        db.session.delete(n)
        db.session.commit()
    return redirect('/notices')
 
# Complaint delete
@app.route('/delete_complaint/<int:id>')
def delete_complaint(id):
    if session.get('role') != 'Admin':
        return redirect('/complaints')
    c = Complaint.query.get(id)
    if c:
        # Replies bhi delete karo
        ComplaintReply.query.filter_by(complaint_id=id).delete()
        db.session.delete(c)
        db.session.commit()
    return redirect('/complaints')
 
# Rule delete
@app.route('/delete_rule/<int:id>')
def delete_rule(id):
    if session.get('role') != 'Admin':
        return redirect('/rules')
    r = Rule.query.get(id)
    if r:
        db.session.delete(r)
        db.session.commit()
    return redirect('/rules')
 
# Resource delete
@app.route('/delete_resource/<int:id>')
def delete_resource(id):
    if session.get('role') != 'Admin':
        return redirect('/resources')
    r = Resource.query.get(id)
    if r:
        db.session.delete(r)
        db.session.commit()
    return redirect('/resources')
 
# Entry/Exit delete
@app.route('/delete_all_entry_exit')
def delete_all_entry_exit():
    if session.get('role') != 'Admin':
        return redirect('/entry_exit')
    EntryExit.query.delete()
    db.session.commit()
    return redirect('/entry_exit')

# Single Entry/Exit log delete karne ke liye
@app.route('/delete_entry_exit/<int:id>')
def delete_entry_exit(id):
    if session.get('role') != 'Admin':
        return redirect('/entry_exit')
    log = EntryExit.query.get(id)
    if log:
        db.session.delete(log)
        db.session.commit()
    return redirect('/entry_exit')
 
# Announcement delete
@app.route('/delete_announcement/<int:id>')
def delete_announcement(id):
    if session.get('role') != 'Admin':
        return redirect('/announcements')
    a = Announcement.query.get(id)
    if a:
        db.session.delete(a)
        db.session.commit()
    return redirect('/announcements')
 
 # ===== EDIT ROUTES =====

@app.route('/edit_emergency/<int:id>', methods=['GET', 'POST'])
def edit_emergency(id):
    if session.get('role') != 'Admin':
        return redirect('/emergency')
    e = Emergency.query.get_or_404(id)
    if request.method == 'POST':
        e.title = request.form['title']
        e.contact = request.form['contact']
        db.session.commit()
        return redirect('/emergency')
    return render_template('edit_emergency.html', e=e)

@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    if session.get('role') != 'Admin':
        return redirect('/students')
    s = Student.query.get_or_404(id)
    if request.method == 'POST':
        s.name = request.form['name']
        s.roll_no = request.form['roll_no']
        s.branch = request.form['branch']
        s.year = request.form['year']
        s.hostel = request.form['hostel']
        s.room = request.form['room']
        s.phone = request.form['phone']
        db.session.commit()
        return redirect('/students')
    return render_template('edit_student.html', s=s)

@app.route('/edit_notice/<int:id>', methods=['GET', 'POST'])
def edit_notice(id):
    if session.get('role') != 'Admin':
        return redirect('/notices')
    n = Notice.query.get_or_404(id)
    if request.method == 'POST':
        n.title = request.form['title']
        n.description = request.form['description']
        n.category = request.form['category']
        db.session.commit()
        return redirect('/notices')
    return render_template('edit_notice.html', n=n)

@app.route('/edit_rule/<int:id>', methods=['GET', 'POST'])
def edit_rule(id):
    if session.get('role') != 'Admin':
        return redirect('/rules')
    r = Rule.query.get_or_404(id)
    if request.method == 'POST':
        r.content = request.form['content']
        db.session.commit()
        return redirect('/rules')
    return render_template('edit_rule.html', r=r)

@app.route('/edit_complaint/<int:id>', methods=['GET', 'POST'])
def edit_complaint(id):
    if session.get('role') != 'Admin':
        return redirect('/complaints')
    c = Complaint.query.get_or_404(id)
    if request.method == 'POST':
        c.category = request.form['category']
        c.description = request.form['description']
        c.status = request.form['status']
        db.session.commit()
        return redirect('/complaints')
    return render_template('edit_complaint.html', c=c)

@app.route('/get_stats')
def get_stats():
    from flask import jsonify
    return jsonify({
        'complaints': Complaint.query.count(),
        'notices': Notice.query.count()
    })

@app.route('/parent_queries')
def parent_queries():
    role = session.get('role')
    if role == "Admin":
        queries = ParentQuery.query.order_by(ParentQuery.date.desc()).all()
    else:
        queries = ParentQuery.query.filter_by(
            parent_name=session.get('name')
        ).order_by(ParentQuery.date.desc()).all()
    return render_template('parent_queries.html', queries=queries, role=role)

@app.route('/add_query', methods=['POST'])
def add_query():
    if session.get('role') != 'Parent':
        return redirect('/dashboard')
    q = ParentQuery(
        parent_name=session.get('name'),
        subject=request.form['subject'],
        message=request.form['message']
    )
    db.session.add(q)
    db.session.commit()
    return redirect('/parent_queries')

@app.route('/reply_query/<int:id>', methods=['POST'])
def reply_query(id):
    if session.get('role') != 'Admin':
        return redirect('/parent_queries')
    q = ParentQuery.query.get_or_404(id)
    q.reply = request.form['reply']
    db.session.commit()
    return redirect('/parent_queries')

@app.route('/delete_query/<int:id>')
def delete_query(id):
    if session.get('role') != 'Admin':
        return redirect('/parent_queries')
    q = ParentQuery.query.get_or_404(id)
    db.session.delete(q)
    db.session.commit()
    return redirect('/parent_queries')
# ================= RUN =================

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

         # ✅ DEFAULT ADMIN ACCOUNT (sirf ek baar banega)
        if not User.query.filter_by(username="admin").first():
            db.session.add(User(
                name="Hostel Admin",
                username="admin",
                phone="0000000000",
                role="Admin",
                password=generate_password_hash("admin123")
            ))
            db.session.commit()
           # print("✅ Admin account created: username=admin, password=admin123")


        if Emergency.query.count() == 0:
            db.session.add_all([
                Emergency(title="Warden", contact="9876543210"),
                Emergency(title="Security", contact="9999999999"),
                Emergency(title="Medical", contact="108")
            ])
            db.session.commit()
    app.run(debug=True)
