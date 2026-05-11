import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def save_order(name, pizza, takeaway,total_price):
    conn = None
    cur = None
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT"))
        )

        cur = conn.cursor()

        cur.execute(
            '''
            INSERT INTO orders (customer_name, pizza, take_away, total_price)
            VALUES (%s, %s, %s, %s)
            ''',
            (name, pizza, takeaway,total_price)
        )

        conn.commit()

    except Exception as e:
        print("DB ERROR:", e)

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

