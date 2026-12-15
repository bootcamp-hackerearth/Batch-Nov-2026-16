import os
import uuid
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

def new_id():
    return str(uuid.uuid4())


def find_ncr(cursor, ncr_id):
    cursor.execute("SELECT * FROM ncr WHERE ncr_id = %s", (ncr_id,))
    return cursor.fetchone()

def add_log(cursor, entity, entity_id, from_status, to_status, actor):
    sql = """INSERT INTO transition_log
             (entity, entity_id, from_status, to_status, actor)
             VALUES (%s, %s, %s, %s, %s)"""
    cursor.execute(sql,(entity, entity_id, from_status, to_status, actor))

def change_status(cursor, ncr, new_status, actor):
    cursor.execute("UPDATE ncr SET status = %s WHERE ncr_id = %s",(new_status, ncr["ncr_id"]))
    
    add_log(cursor,"ncr",ncr["ncr_id"],ncr["status"],new_status,actor)


def missing_fields(data, names):
    return [
        name for name in names if data.get(name) in (None, "")
    ]
