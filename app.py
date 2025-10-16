from sqlalchemy import create_engine, text
from datetime import datetime
import pandas as pd
import streamlit as st

# Replace with your RDS endpoint, username, password, and database
DB_ENDPOINT = "mood-tracker-db.cfkgmec2c18o.eu-north-1.rds.amazonaws.com"
DB_USER = "admin"
DB_PASSWORD = "rajumood"
DB_NAME = "moodtracker"

# SQLAlchemy connection string
engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_ENDPOINT}:3306/{DB_NAME}")

# Create table if not exists
# Ensure the table exists (use a small transactional block)
create_table_sql = text(
    """
    CREATE TABLE IF NOT EXISTS moods (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(100),
        email VARCHAR(100),
        mood VARCHAR(50),
        note TEXT,
        timestamp DATETIME
    )
    """
)

with engine.begin() as conn:
    # exec_driver_sql executes raw SQL strings on the DBAPI connection;
    # but passing a text() object to execute via the connection is fine.
    conn.execute(create_table_sql)

# Streamlit UI
st.title("🌤️ Daily Mood Tracker")
username = st.text_input("Enter your name:")
email = st.text_input("Enter your email:")
mood = st.selectbox("How are you feeling today?", ["😊 Happy", "😐 Neutral", "😔 Sad", "😤 Stressed", "😎 Excited"])
note = st.text_area("Add a short note (optional)")

if st.button("Save Entry"):
    if not username or not email:
        st.error("Please enter name and email.")
    else:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with engine.begin() as conn:
            insert_stmt = text(
                "INSERT INTO moods (username, email, mood, note, timestamp) VALUES (:username, :email, :mood, :note, :timestamp)"
            )
            conn.execute(insert_stmt, {
                "username": username,
                "email": email,
                "mood": mood,
                "note": note,
                "timestamp": timestamp,
            })
        st.success("✅ Entry saved!")

# Display history
with engine.connect() as conn:
    df = pd.read_sql_query(text("SELECT * FROM moods ORDER BY timestamp DESC"), conn)

if not df.empty:
    st.subheader("📅 Mood History")
    st.dataframe(df)
    st.subheader("📊 Mood Overview")
    st.bar_chart(df["mood"].value_counts())
