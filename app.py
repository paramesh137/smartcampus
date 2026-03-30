"""
SmartCampus+ Backend - Flask API Server
Run: pip install flask flask-cors opencv-python numpy Pillow
Then: python app.py
"""

from flask import Flask, jsonify, request, send_file, render_template_string
from flask_cors import CORS
import sqlite3, json, os, base64, io
from datetime import datetime, date
from functools import wraps

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

DB_PATH = "smartcampus.db"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# DATABASE SETUP
# ─────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    
    c.executescript("""
    CREATE TABLE IF NOT EXISTS students (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        department TEXT,
        semester INTEGER DEFAULT 1,
        cgpa REAL DEFAULT 0.0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        date TEXT,
        subject TEXT,
        status TEXT CHECK(status IN ('Present','Absent','Late')),
        marked_by TEXT DEFAULT 'System',
        image_path TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS marks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT UNIQUE,
        mathematics INTEGER DEFAULT 0,
        physics INTEGER DEFAULT 0,
        cs_fundamentals INTEGER DEFAULT 0,
        dsa INTEGER DEFAULT 0,
        oops INTEGER DEFAULT 0,
        dbms INTEGER DEFAULT 0,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        subject TEXT,
        title TEXT,
        due_date TEXT,
        status TEXT DEFAULT 'pending',
        score INTEGER,
        FOREIGN KEY (student_id) REFERENCES students(id)
    );

    CREATE TABLE IF NOT EXISTS notices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT,
        category TEXT DEFAULT 'general',
        author TEXT DEFAULT 'Admin',
        image_path TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY,
        email TEXT UNIQUE,
        password TEXT,
        name TEXT
    );
    """)
    
    # Seed demo data
    try:
        c.execute("INSERT OR IGNORE INTO admins VALUES (1,'admin@campus.edu','admin123','Campus Admin')")
        
        students = [
            ('611823104011','gopi','gopal@gmail.com','gopal123','Computer Science',5,8.4),
            ('611823104012','akash','akash@gmail.com','akash123','Computer Science',5,9.1),
            ('611823104013','yarab','yarab@gmail.com','yarab123','Electronics',3,7.8),
            ('611823104014','harish','harish@gmail.com','harish123','Mechanical',6,8.9),
            ('611823104015','jeevan','jeevan@gmail.com','jeevan123','Civil',4,7.5),
            ('611823104016','inba','inba@gmail.com','inba123','Mathematics',2,6.9),
        ]
        for s in students:
            c.execute("INSERT OR IGNORE INTO students (id,name,email,password,department,semester,cgpa) VALUES (?,?,?,?,?,?,?)", s)
        
        marks_data = [
            ('611823104011',78,82,91,85,88,76),
            ('611823104012',92,88,95,91,93,89),
            ('611823104013',65,72,68,61,70,64),
            ('611823104014',88,90,86,89,91,87),
            ('611823104015',72,68,74,70,75,71),
            ('611823104016',55,60,58,52,61,57),
        ]
        for m in marks_data:
            c.execute("INSERT OR IGNORE INTO marks (student_id,mathematics,physics,cs_fundamentals,dsa,oops,dbms) VALUES (?,?,?,?,?,?,?)", m)
        
        attendance_data = [
            ('611823104011','2025-03-20','Data Structures','Present','AI System'),
            ('611823104011','2025-03-19','Mathematics','Present','Dr. Kumar'),
            ('611823104011','2025-03-18','OOPs Concepts','Absent','AI System'),
            ('611823104011','2025-03-17','DBMS','Present','AI System'),
            ('611823104011','2025-03-16','Physics','Late','Prof. Singh'),
            ('611823104012','2025-03-20','Data Structures','Present','AI System'),
            ('611823104013','2025-03-20','Electronics','Absent','AI System'),
        ]
        for a in attendance_data:
            c.execute("INSERT INTO attendance (student_id,date,subject,status,marked_by) VALUES (?,?,?,?,?)", a)
        
        notices = [
            ('End Semester Exam Schedule','Exams commence April 15th. Collect hall tickets from exam section.','exam','Dean Academics'),
            ('TechFusion 2025','Annual Tech Fest on March 28-29. Register for hackathon and coding competitions!','event','Student Council'),
            ('Library Timing Extended','Library open till 10 PM on weekdays during exam prep period.','general','Library Committee'),
        ]
        for n in notices:
            c.execute("INSERT OR IGNORE INTO notices (title,content,category,author) VALUES (?,?,?,?)", n)
        
        assignments = [
            ('CS2024001','Data Structures','Binary Tree Implementation','2025-03-25','pending',None),
            ('CS2024001','Database Management','ER Diagram for Hospital System','2025-03-22','submitted',88),
            ('CS2024001','OOPs Concepts','Design Patterns Report','2025-03-28','pending',None),
        ]
        for a in assignments:
            c.execute("INSERT INTO assignments (student_id,subject,title,due_date,status,score) VALUES (?,?,?,?,?,?)", a)
        
    except Exception as e:
        print(f"Seed warning (probably already seeded): {e}")
    
    conn.commit()
    conn.close()

# ─────────────────────────────────────────────
# SERVE FRONTEND
# ─────────────────────────────────────────────
@app.route('/')
@app.route('/index.html')
def serve_frontend():
    try:
        with open(os.path.join(os.path.dirname(__file__), 'index.html'), 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return jsonify({'error': 'index.html not found'}), 404

# ─────────────────────────────────────────────
# AUTH ROUTES
# ─────────────────────────────────────────────
@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email','').strip()
    password = data.get('password','').strip()
    role = data.get('role','student')
    
    conn = get_db()
    c = conn.cursor()
    
    if role == 'admin':
        admin = c.execute("SELECT * FROM admins WHERE email=? AND password=?", (email, password)).fetchone()
        conn.close()
        if admin:
            return jsonify({ 'success': True, 'role': 'admin', 'name': admin['name'], 'token': 'admin-token-xyz' })
        return jsonify({ 'success': False, 'message': 'Invalid admin credentials' }), 401
    
    student = c.execute("SELECT * FROM students WHERE email=? AND password=?", (email, password)).fetchone()
    conn.close()
    if student:
        return jsonify({ 'success': True, 'role': 'student', 'student': dict(student) })
    return jsonify({ 'success': False, 'message': 'Invalid credentials' }), 401

@app.route('/api/auth/signup', methods=['POST'])
def signup():
    data = request.json
    try:
        conn = get_db()
        c = conn.cursor()
        c.execute(
            "INSERT INTO students (id,name,email,password,department,semester) VALUES (?,?,?,?,?,?)",
            (data['id'], data['name'], data['email'], data['password'], data.get('department','General'), 1)
        )
        c.execute("INSERT INTO marks (student_id) VALUES (?)", (data['id'],))
        conn.commit()
        conn.close()
        return jsonify({ 'success': True, 'message': 'Account created!' })
    except sqlite3.IntegrityError:
        return jsonify({ 'success': False, 'message': 'Email already registered' }), 409

# ─────────────────────────────────────────────
# STUDENT ROUTES
# ─────────────────────────────────────────────
@app.route('/api/students', methods=['GET'])
def get_students():
    conn = get_db()
    students = conn.execute("SELECT * FROM students").fetchall()
    result = []
    for s in students:
        att_records = conn.execute("SELECT COUNT(*) as total, SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present FROM attendance WHERE student_id=?", (s['id'],)).fetchone()
        total = att_records['total'] or 1
        pct = round((att_records['present'] or 0) / total * 100, 1)
        student_dict = dict(s)
        student_dict['attendance_pct'] = pct
        result.append(student_dict)
    conn.close()
    return jsonify(result)

@app.route('/api/students/<student_id>', methods=['GET'])
def get_student(student_id):
    conn = get_db()
    s = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if not s:
        conn.close()
        return jsonify({'error': 'Student not found'}), 404
    att = conn.execute("SELECT COUNT(*) as total, SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present FROM attendance WHERE student_id=?", (student_id,)).fetchone()
    marks = conn.execute("SELECT * FROM marks WHERE student_id=?", (student_id,)).fetchone()
    assignments = conn.execute("SELECT * FROM assignments WHERE student_id=?", (student_id,)).fetchall()
    conn.close()
    
    total = att['total'] or 1
    pct = round((att['present'] or 0) / total * 100, 1)
    
    return jsonify({
        'student': dict(s),
        'attendance_pct': pct,
        'marks': dict(marks) if marks else {},
        'assignments': [dict(a) for a in assignments]
    })

@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.json
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO students (id,name,email,password,department,semester,cgpa) VALUES (?,?,?,?,?,?,?)",
            (data['id'], data['name'], data['email'], data.get('password','campus123'), data.get('department','General'), data.get('semester',1), 0.0)
        )
        conn.execute("INSERT INTO marks (student_id) VALUES (?)", (data['id'],))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': f"Student {data['name']} added"})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/students/<student_id>', methods=['PUT'])
def update_student(student_id):
    data = request.json
    conn = get_db()
    conn.execute("UPDATE students SET name=?, email=?, department=?, semester=?, cgpa=? WHERE id=?",
                 (data.get('name'), data.get('email'), data.get('department'), data.get('semester'), data.get('cgpa', 0.0), student_id))
    if data.get('password'):
        conn.execute("UPDATE students SET password=? WHERE id=?", (data['password'], student_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Student updated successfully'})

@app.route('/api/students/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
    conn.execute("DELETE FROM marks WHERE student_id=?", (student_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# ─────────────────────────────────────────────
# ATTENDANCE ROUTES
# ─────────────────────────────────────────────
@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    student_id = request.args.get('student_id')
    conn = get_db()
    if student_id:
        records = conn.execute("SELECT * FROM attendance WHERE student_id=? ORDER BY date DESC", (student_id,)).fetchall()
    else:
        records = conn.execute("SELECT * FROM attendance ORDER BY date DESC LIMIT 100").fetchall()
    conn.close()
    return jsonify([dict(r) for r in records])

@app.route('/api/attendance', methods=['POST'])
def mark_attendance():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO attendance (student_id,date,subject,status,marked_by,image_path) VALUES (?,?,?,?,?,?)",
        (data['student_id'], data.get('date', str(date.today())), data['subject'],
         data['status'], data.get('marked_by', 'AI System'), data.get('image_path'))
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': f"Attendance marked for {data['student_id']}"})

# AI face attendance endpoint
@app.route('/api/attendance/ai-recognize', methods=['POST'])
def ai_recognize():
    data = request.json
    frame_b64 = data.get('frame')
    subject = data.get('subject', 'General')

    if not frame_b64:
        return jsonify({'success': False, 'error': 'No frame provided'}), 400

    recognized_students = []
    faces_detected = 0

    try:
        import cv2
        import numpy as np

        # Decode base64 image
        img_data = base64.b64decode(frame_b64)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({'success': False, 'error': 'Could not decode image'}), 400

        # Detect faces with Haar Cascade
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(cascade_path)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))
        faces_detected = len(faces)

        # Load trained LBPH model
        model_path = os.path.join(os.path.dirname(__file__), 'face_recognition', 'trained_model.yml')
        labels_path = os.path.join(os.path.dirname(__file__), 'face_recognition', 'labels.json')

        if not os.path.exists(model_path):
            return jsonify({
                'success': False,
                'error': 'Model not trained yet. Run train_model.py first.',
                'faces_detected': faces_detected,
                'recognized': []
            })

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(model_path)

        with open(labels_path, 'r') as f:
            labels = json.load(f)

        # Try to recognize each detected face
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            face_resized = cv2.resize(face_roi, (100, 100))
            label_id, confidence = recognizer.predict(face_resized)

            if confidence < 80:
                student_id = labels.get(str(label_id))
                if student_id:
                    # Save capture image
                    captures_dir = os.path.join(os.path.dirname(__file__), 'face_recognition', 'captures')
                    os.makedirs(captures_dir, exist_ok=True)
                    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                    img_path = os.path.join(captures_dir, f'{student_id}_{ts}.jpg')
                    cv2.imwrite(img_path, frame)

                    # Mark attendance in DB
                    conn = get_db()
                    today = str(date.today())
                    existing = conn.execute(
                        "SELECT id FROM attendance WHERE student_id=? AND date=? AND subject=?",
                        (student_id, today, subject)
                    ).fetchone()
                    if not existing:
                        conn.execute(
                            "INSERT INTO attendance (student_id,date,subject,status,marked_by,image_path) VALUES (?,?,?,?,?,?)",
                            (student_id, today, subject, 'Present', 'AI Face Recognition', img_path)
                        )
                        conn.commit()
                    conn.close()

                    recognized_students.append({
                        'student_id': student_id,
                        'confidence': round(100 - confidence, 1),
                        'time': datetime.now().strftime('%H:%M:%S')
                    })

        return jsonify({
            'success': True,
            'recognized': recognized_students,
            'faces_detected': faces_detected
        })

    except ImportError:
        return jsonify({
            'success': False,
            'error': 'OpenCV not installed. Run: pip install opencv-contrib-python',
            'faces_detected': 0,
            'recognized': []
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'faces_detected': faces_detected,
            'recognized': []
        }), 500

# ─────────────────────────────────────────────
# MARKS ROUTES
# ─────────────────────────────────────────────
@app.route('/api/marks/<student_id>', methods=['GET'])
def get_marks(student_id):
    conn = get_db()
    marks = conn.execute("SELECT * FROM marks WHERE student_id=?", (student_id,)).fetchone()
    conn.close()
    return jsonify(dict(marks) if marks else {})

@app.route('/api/marks/<student_id>', methods=['PUT'])
def update_marks(student_id):
    data = request.json
    conn = get_db()
    conn.execute("""UPDATE marks SET mathematics=?,physics=?,cs_fundamentals=?,dsa=?,oops=?,dbms=?,updated_at=? WHERE student_id=?""",
                 (data.get('mathematics',0), data.get('physics',0), data.get('cs_fundamentals',0),
                  data.get('dsa',0), data.get('oops',0), data.get('dbms',0), datetime.now().isoformat(), student_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# ─────────────────────────────────────────────
# NOTICES ROUTES
# ─────────────────────────────────────────────
@app.route('/api/notices', methods=['GET'])
def get_notices():
    conn = get_db()
    notices = conn.execute("SELECT * FROM notices ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([dict(n) for n in notices])

@app.route('/api/notices', methods=['POST'])
def post_notice():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO notices (title,content,category,author) VALUES (?,?,?,?)",
        (data['title'], data['content'], data.get('category','general'), data.get('author','Admin'))
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Notice posted!'})

# ─────────────────────────────────────────────
# ASSIGNMENTS ROUTES
# ─────────────────────────────────────────────
@app.route('/api/assignments', methods=['GET'])
def get_all_assignments():
    student_id = request.args.get('student_id')
    conn = get_db()
    if student_id:
        assignments = conn.execute("SELECT * FROM assignments WHERE student_id=? ORDER BY due_date DESC", (student_id,)).fetchall()
    else:
        assignments = conn.execute("SELECT * FROM assignments ORDER BY due_date DESC").fetchall()
    conn.close()
    return jsonify([dict(a) for a in assignments])

@app.route('/api/assignments', methods=['POST'])
def create_assignment():
    data = request.json
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO assignments (student_id, subject, title, due_date, status) VALUES (?,?,?,?,?)",
            (data['student_id'], data['subject'], data['title'], data['due_date'], data.get('status', 'pending'))
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Assignment created'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/assignments/<int:assignment_id>', methods=['PUT'])
def update_assignment(assignment_id):
    data = request.json
    conn = get_db()
    conn.execute(
        "UPDATE assignments SET subject=?, title=?, due_date=?, status=?, score=? WHERE id=?",
        (data.get('subject'), data.get('title'), data.get('due_date'), data.get('status'), data.get('score'), assignment_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/assignments/<int:assignment_id>', methods=['DELETE'])
def delete_assignment(assignment_id):
    conn = get_db()
    conn.execute("DELETE FROM assignments WHERE id=?", (assignment_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# ─────────────────────────────────────────────
# REPORTS / ANALYTICS
# ─────────────────────────────────────────────
@app.route('/api/analytics/overview', methods=['GET'])
def analytics_overview():
    conn = get_db()
    total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    total_attendance = conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
    total_notices = conn.execute("SELECT COUNT(*) FROM notices").fetchone()[0]
    total_assignments = conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0]
    
    # Average attendance per student
    avg_att = conn.execute("""
        SELECT AVG(pct) FROM (
            SELECT student_id, ROUND(SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) as pct
            FROM attendance GROUP BY student_id
        )
    """).fetchone()[0]
    
    low_att_count = conn.execute("""
        SELECT COUNT(*) FROM (
            SELECT student_id FROM attendance GROUP BY student_id
            HAVING SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END)*100.0/COUNT(*) < 75
        )
    """).fetchone()[0]
    
    # Assignment statistics
    submitted_count = conn.execute("SELECT COUNT(*) FROM assignments WHERE status='submitted'").fetchone()[0]
    pending_count = conn.execute("SELECT COUNT(*) FROM assignments WHERE status='pending'").fetchone()[0]
    
    conn.close()
    return jsonify({
        'total_students': total_students,
        'total_attendance_records': total_attendance,
        'total_notices': total_notices,
        'total_assignments': total_assignments,
        'average_attendance': round(avg_att or 0, 1),
        'low_attendance_alerts': low_att_count,
        'submitted_assignments': submitted_count,
        'pending_assignments': pending_count
    })

@app.route('/api/analytics/attendance-stats', methods=['GET'])
def attendance_stats():
    conn = get_db()
    records = conn.execute("""
        SELECT student_id, 
               COUNT(*) as total,
               SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
               SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END) as absent,
               SUM(CASE WHEN status='Late' THEN 1 ELSE 0 END) as late
        FROM attendance
        GROUP BY student_id
        ORDER BY student_id
    """).fetchall()
    
    result = []
    for r in records:
        pct = round((r['present'] or 0) * 100.0 / (r['total'] or 1), 1) if r['total'] else 0
        result.append({
            'student_id': r['student_id'],
            'total': r['total'],
            'present': r['present'] or 0,
            'absent': r['absent'] or 0,
            'late': r['late'] or 0,
            'percentage': pct
        })
    
    conn.close()
    return jsonify(result)

@app.route('/api/analytics/marks-stats', methods=['GET'])
def marks_stats():
    conn = get_db()
    marks = conn.execute("SELECT * FROM marks").fetchall()
    conn.close()
    return jsonify([dict(m) for m in marks])

@app.route('/api/reports/csv/<student_id>/<report_type>', methods=['GET'])
def generate_csv(student_id, report_type):
    conn = get_db()
    output = io.StringIO()
    
    if report_type == 'attendance':
        output.write('Date,Subject,Status,Marked By\n')
        records = conn.execute("SELECT date,subject,status,marked_by FROM attendance WHERE student_id=? ORDER BY date DESC", (student_id,)).fetchall()
        for r in records:
            output.write(f"{r['date']},{r['subject']},{r['status']},{r['marked_by']}\n")
    
    elif report_type == 'marks':
        output.write('Subject,Marks,Grade\n')
        marks = conn.execute("SELECT * FROM marks WHERE student_id=?", (student_id,)).fetchone()
        if marks:
            subjects = {'mathematics':'Mathematics','physics':'Physics','cs_fundamentals':'CS Fundamentals','dsa':'Data Structures','oops':'OOPs','dbms':'DBMS'}
            for k, label in subjects.items():
                score = marks[k]
                grade = 'O' if score>=90 else 'A+' if score>=80 else 'A' if score>=70 else 'B+' if score>=60 else 'B' if score>=50 else 'C'
                output.write(f"{label},{score},{grade}\n")
    
    conn.close()
    output.seek(0)
    return send_file(io.BytesIO(output.read().encode()), mimetype='text/csv',
                     as_attachment=True, download_name=f"{student_id}_{report_type}_report.csv")

# ─────────────────────────────────────────────
# ADMIN ROUTES
# ─────────────────────────────────────────────
@app.route('/api/admin/dashboard', methods=['GET'])
def admin_dashboard():
    """Get admin dashboard summary"""
    conn = get_db()
    
    # Get all analytics
    total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    total_attendance = conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
    total_notices = conn.execute("SELECT COUNT(*) FROM notices").fetchone()[0]
    total_assignments = conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0]
    
    # Recent notices
    recent_notices = conn.execute("SELECT * FROM notices ORDER BY created_at DESC LIMIT 5").fetchall()
    
    # Low attendance students
    low_att_students = conn.execute("""
        SELECT s.id, s.name, ROUND(SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END)*100.0/COUNT(*), 1) as att_pct
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id
        HAVING att_pct < 75
        ORDER BY att_pct ASC
    """).fetchall()
    
    conn.close()
    
    return jsonify({
        'summary': {
            'total_students': total_students,
            'total_attendance': total_attendance,
            'total_notices': total_notices,
            'total_assignments': total_assignments
        },
        'recent_notices': [dict(n) for n in recent_notices],
        'low_attendance_alerts': [dict(s) for s in low_att_students]
    })

@app.route('/api/admin/notices/<int:notice_id>', methods=['PUT'])
def update_notice(notice_id):
    data = request.json
    conn = get_db()
    conn.execute(
        "UPDATE notices SET title=?, content=?, category=?, author=? WHERE id=?",
        (data.get('title'), data.get('content'), data.get('category'), data.get('author'), notice_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/admin/notices/<int:notice_id>', methods=['DELETE'])
def delete_notice(notice_id):
    conn = get_db()
    conn.execute("DELETE FROM notices WHERE id=?", (notice_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/admin/attendance/mark-bulk', methods=['POST'])
def mark_attendance_bulk():
    """Mark attendance for multiple students at once"""
    data = request.json
    student_ids = data.get('student_ids', [])
    subject = data.get('subject', 'General')
    status = data.get('status', 'Present')
    today = str(date.today())
    
    conn = get_db()
    for student_id in student_ids:
        # Check if already marked today
        existing = conn.execute(
            "SELECT id FROM attendance WHERE student_id=? AND date=? AND subject=?",
            (student_id, today, subject)
        ).fetchone()
        if not existing:
            conn.execute(
                "INSERT INTO attendance (student_id,date,subject,status,marked_by) VALUES (?,?,?,?,?)",
                (student_id, today, subject, status, 'Admin')
            )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': f'Attendance marked for {len(student_ids)} students'})

@app.route('/api/admin/assignments/assign-bulk', methods=['POST'])
def assign_bulk():
    """Create assignment for multiple students"""
    data = request.json
    student_ids = data.get('student_ids', [])
    
    conn = get_db()
    for student_id in student_ids:
        conn.execute(
            "INSERT INTO assignments (student_id, subject, title, due_date, status) VALUES (?,?,?,?,?)",
            (student_id, data['subject'], data['title'], data['due_date'], 'pending')
        )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': f'Assignment created for {len(student_ids)} students'})

if __name__ == '__main__':
    init_db()
    print("✅ SmartCampus+ Backend running at http://localhost:5000")
    print("📊 API Endpoints:")
    print("   POST /api/auth/login")
    print("   GET  /api/students")
    print("   GET  /api/attendance?student_id=CS2024001")
    print("   POST /api/notices")
    print("   GET  /api/analytics/overview")
    app.run(debug=True, port=5000)
