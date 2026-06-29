from flask import Flask, render_template, request, redirect, session
import mysql.connector
from config import *

app = Flask(__name__)
app.secret_key = SECRET_KEY

db = mysql.connector.connect(
    host=MYSQL_HOST,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD,
    database=MYSQL_DATABASE
)

# ---------------- HOME ----------------

@app.route('/')
def home():
    return render_template('login.html')


# ---------------- LOGIN ----------------

@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE username=%s AND password=%s",
        (username, password)
    )

    user = cursor.fetchone()

    if user:
        session['user'] = user['username']
        return redirect('/dashboard')

    return "Invalid Username or Password"


# ---------------- DASHBOARD ----------------

@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_students FROM students")
    total_students = cursor.fetchone()['total_students']

    cursor.execute("SELECT SUM(paid_fee) AS total_paid FROM students")
    paid_result = cursor.fetchone()

    total_paid = 0
    if paid_result['total_paid']:
        total_paid = paid_result['total_paid']

    cursor.execute("SELECT SUM(due_fee) AS total_due FROM students")
    due_result = cursor.fetchone()

    total_due = 0
    if due_result['total_due']:
        total_due = due_result['total_due']

    return render_template(
        'dashboard.html',
        username=session['user'],
        total_students=total_students,
        total_paid=total_paid,
        total_due=total_due
    )


# ---------------- STUDENTS LIST + SEARCH ----------------

@app.route('/students')
def students():

    if 'user' not in session:
        return redirect('/')

    search = request.args.get('search', '')

    cursor = db.cursor(dictionary=True)

    if search:
        cursor.execute("""
            SELECT * FROM students
            WHERE student_name LIKE %s
            OR mobile LIKE %s
        """, (f"%{search}%", f"%{search}%"))
    else:
        cursor.execute("SELECT * FROM students")

    student_list = cursor.fetchall()

    return render_template(
        'students.html',
        students=student_list,
        search=search
    )


# ---------------- ADD STUDENT PAGE ----------------

@app.route('/student/add')
def add_student_page():

    if 'user' not in session:
        return redirect('/')

    return render_template('student_add.html')


# ---------------- SAVE STUDENT ----------------

@app.route('/student/save', methods=['POST'])
def save_student():

    name = request.form['student_name']
    mobile = request.form['mobile']
    email = request.form['email']
    course = request.form['course']
    admission_date = request.form['admission_date']

    total_fee = float(request.form['total_fee'])
    paid_fee = float(request.form['paid_fee'])

    due_fee = total_fee - paid_fee

    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO students
        (
            student_name,
            mobile,
            email,
            course,
            admission_date,
            total_fee,
            paid_fee,
            due_fee
        )
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s)
    """,
    (
        name,
        mobile,
        email,
        course,
        admission_date,
        total_fee,
        paid_fee,
        due_fee
    ))

    db.commit()

    return redirect('/students')
# ---------------- EDIT STUDENT PAGE ----------------

@app.route('/student/edit/<int:id>')
def edit_student(id):

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    student = cursor.fetchone()

    return render_template(
        'student_edit.html',
        student=student
    )


# ---------------- UPDATE STUDENT ----------------

@app.route('/student/update/<int:id>', methods=['POST'])
def update_student(id):

    if 'user' not in session:
        return redirect('/')

    name = request.form['student_name']
    mobile = request.form['mobile']
    email = request.form['email']
    course = request.form['course']

    total_fee = float(request.form['total_fee'])
    paid_fee = float(request.form['paid_fee'])

    due_fee = total_fee - paid_fee

    cursor = db.cursor()

    cursor.execute("""
        UPDATE students
        SET
            student_name=%s,
            mobile=%s,
            email=%s,
            course=%s,
            total_fee=%s,
            paid_fee=%s,
            due_fee=%s
        WHERE id=%s
    """,
    (
        name,
        mobile,
        email,
        course,
        total_fee,
        paid_fee,
        due_fee,
        id
    ))

    db.commit()

    return redirect('/students')


# ---------------- DELETE STUDENT ----------------

@app.route('/student/delete/<int:id>')
def delete_student(id):

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect('/students')

# ---------------- COURSES ----------------

@app.route('/courses')
def courses():

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM courses
        ORDER BY id DESC
    """)

    course_list = cursor.fetchall()

    return render_template(
        'courses.html',
        courses=course_list
    )
# ---------------- SAVE COURSE ----------------
@app.route('/course/save', methods=['POST'])
def save_course():

    if 'user' not in session:
        return redirect('/')

    course_name = request.form['course_name']
    fee = request.form['fee']

    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO courses
        (
            course_name,
            fee
        )
        VALUES(%s,%s)
    """,
    (
        course_name,
        fee
    ))

    db.commit()

    return redirect('/courses')

# ---------------- LMS ----------------

@app.route('/lms')
def lms():

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
    """)

    student_list = cursor.fetchall()

    return render_template(
        'lms.html',
        students=student_list
    )

# ---------------- UPDATE LMS PROGRESS ----------------

@app.route('/lms/update/<int:id>', methods=['POST'])
def update_lms(id):

    if 'user' not in session:
        return redirect('/')

    progress = request.form['progress']

    cursor = db.cursor()

    cursor.execute(
        "UPDATE students SET progress=%s WHERE id=%s",
        (progress, id)
    )

    db.commit()

    return redirect('/lms')
# ---------------- FEE MANAGEMENT ----------------

@app.route('/fees')
def fees():

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
    """)

    students = cursor.fetchall()

    return render_template(
        'fees.html',
        students=students
    )
# ---------------- DEMO LEADS ----------------

@app.route('/leads')
def leads():

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM leads
        ORDER BY id DESC
    """)

    lead_list = cursor.fetchall()

    return render_template(
        'leads.html',
        leads=lead_list
    )


# ---------------- SAVE LEAD ----------------

@app.route('/lead/save', methods=['POST'])
def save_lead():

    if 'user' not in session:
        return redirect('/')

    name = request.form['name']
    mobile = request.form['mobile']
    course = request.form['course']
    message = request.form['message']

    cursor = db.cursor()

    cursor.execute("""
        INSERT INTO leads
        (
            name,
            mobile,
            course,
            message
        )
        VALUES(%s,%s,%s,%s)
    """,
    (
        name,
        mobile,
        course,
        message
    ))

    db.commit()

    return redirect('/leads')
# ---------------- EDIT LEAD PAGE ----------------

@app.route('/lead/edit/<int:id>')
def edit_lead(id):

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM leads WHERE id=%s",
        (id,)
    )

    lead = cursor.fetchone()

    return render_template(
        'lead_edit.html',
        lead=lead
    )


# ---------------- UPDATE LEAD ----------------

@app.route('/lead/update/<int:id>', methods=['POST'])
def update_lead(id):

    if 'user' not in session:
        return redirect('/')

    name = request.form['name']
    mobile = request.form['mobile']
    course = request.form['course']
    message = request.form['message']

    cursor = db.cursor()

    cursor.execute("""
        UPDATE leads
        SET
            name=%s,
            mobile=%s,
            course=%s,
            message=%s
        WHERE id=%s
    """,
    (
        name,
        mobile,
        course,
        message,
        id
    ))

    db.commit()

    return redirect('/leads')


# ---------------- DELETE LEAD ----------------

@app.route('/lead/delete/<int:id>')
def delete_lead(id):

    if 'user' not in session:
        return redirect('/')

    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM leads WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect('/leads')
# ---------------- LOGOUT ----------------

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# ---------------- RUN APP ----------------

if __name__ == '__main__':
    app.run(debug=True)