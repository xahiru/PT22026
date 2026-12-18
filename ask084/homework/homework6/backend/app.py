from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import os
import time

app = Flask(__name__)
CORS(app)

def get_db():
    for i in range(10):
        try:
            return pymysql.connect(
                host=os.environ.get('DB_HOST', 'db'),
                user=os.environ.get('DB_USER', 'user'),
                password=os.environ.get('DB_PASSWORD', 'password'),
                database=os.environ.get('DB_NAME', 'registration'),
                cursorclass=pymysql.cursors.DictCursor
            )
        except Exception as e:
            print(f"DB connection attempt {i+1} failed: {e}")
            time.sleep(3)
    raise Exception("Could not connect to database")

@app.route('/api/courses', methods=['GET'])
def get_courses():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM courses")
    rows = cur.fetchall()
    conn.close()
    return jsonify(rows)

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    student_name = data.get('student_name')
    course_id = data.get('course_id')
    if not student_name or not course_id:
        return jsonify({'error': 'Missing fields'}), 400
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO registrations (student_name, course_id) VALUES (%s, %s)",
                (student_name, course_id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Registered successfully'}), 201

@app.route('/api/registrations', methods=['GET'])
def get_registrations():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""SELECT r.id, r.student_name, c.name AS course_name
                   FROM registrations r JOIN courses c ON r.course_id = c.id""")
    rows = cur.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
