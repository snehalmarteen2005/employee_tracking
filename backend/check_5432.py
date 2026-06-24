import psycopg2
try:
    conn = psycopg2.connect('postgresql://postgres:postgres@localhost:5432/attendance_tracking')
    cur = conn.cursor()
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='face_embeddings'")
    print('5432:', [r[0] for r in cur.fetchall()])
except Exception as e:
    print('5432 Error:', e)
