import os

from flask import Flask, jsonify, request
import mysql.connector
from dotenv import load_dotenv
import sqlite3
from pathlib import Path

load_dotenv()

app = Flask(__name__)
    
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_NAME = os.getenv("DB_NAME") or "local_api.db"
    
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "local_api.db"

USE_MYSQL = bool(DB_HOST)
PLACEHOLDER = "%s" if USE_MYSQL else "?"

SQLITE_DB_PATH = BASE_DIR / os.getenv("SQLITE_DB_PATH", "local_api.db")
INIT_SQL_PATH = BASE_DIR / "db" / ("init.sql" if USE_MYSQL else "init_SQLLite.sql")

def getConn():
  if USE_MYSQL:
    return mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
    )
  conn = sqlite3.connect(SQLITE_DB_PATH)
  conn.row_factory = sqlite3.Row
  return conn

def init_db():
  if not INIT_SQL_PATH.exists():
      return
  sql_script = INIT_SQL_PATH.read_text(encoding="utf-8")

  if USE_MYSQL:
      conn = getConn()
      try:
          cursor = conn.cursor()
          # multi=True allows executing multiple statements from init.sql in MySQL
          for result in cursor.execute(sql_script, multi=True):
              pass
          conn.commit()
      finally:
          cursor.close()
          conn.close()
  elif not SQLITE_DB_PATH.exists():
      with getConn() as conn:
          conn.executescript(sql_script)

# Run init.sql when the app starts
init_db()

@app.route("/")
def index():
  return jsonify({"message": "Welcome to the Issues API!"}), 200

@app.route("/issues", methods=["POST"])
def post_issues():
  title = request.get_json().get("title")
  if(not title):
    return jsonify({"error": "Missing Title"}), 400;
  
  conn = None
  cursor = None 
  try:
    conn = getConn()
    cursor = conn.cursor()
    print(str(cursor))
    
    sql = f"INSERT INTO issues (title) VALUES ({PLACEHOLDER})"
    values = (title,)
    
    cursor.execute(sql, values)
    conn.commit()
    id = cursor.lastrowid
    print(f"Inserted issue with ID: {id}")
    return jsonify({"id": id}), 201
  except mysql.connector.Error as err:
    if conn:
      conn.rollback()
      return jsonify({"error": str(err)}), 500
  finally:
    if cursor:
      cursor.close()
    if conn:
      conn.close()
  
@app.route("/issues", methods=["GET"])
def get_issues():
  conn = None
  cursor = None
  try:
    conn = getConn()
    cursor = conn.cursor()
  
    sql = "SELECT id, title FROM issues ORDER BY id ASC"
    cursor.execute(sql)
    issues_data = cursor.fetchall()
  
    if USE_MYSQL:
      issues = [{"id": row[0], "title": row[1]} for row in issues_data]
    else:
      issues = [dict(row) for row in issues_data]
    return jsonify(issues), 200
  except mysql.connector.Error as err:
    return jsonify({"error", str(err)}), 500
  finally:
    if cursor:
      cursor.close()
    if conn:
      conn.close()
      
@app.route("/delete_issues", methods=["DELETE"])
def delete_issues():
  conn = None
  cursor = None
  try:
    conn = getConn()
    cursor = conn.cursor()
  
    sql = "DELETE FROM issues"
    cursor.execute(sql)
    conn.commit()
  
    return jsonify({"message": "All issues deleted successfully."}), 200
  except mysql.connector.Error as err:
    if conn:
      conn.rollback()
      return jsonify({"error": str(err)}), 500
  finally:
    if cursor:
      cursor.close()
    if conn:
      conn.close()      
      
if __name__ == "__main__":
  app.run(host="0,0,0,0", port=5000)
