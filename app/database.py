
import sqlite3

DATABASE_NAME = "student_feedback.db"


# Database connection
def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# Create feedback table
def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback TEXT NOT NULL,
            category TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            reason TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# Save student feedback
def save_feedback(feedback, category, sentiment, reason):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feedback
        (feedback, category, sentiment, reason)
        VALUES (?, ?, ?, ?)
    """, (feedback, category, sentiment, reason))

    conn.commit()
    conn.close()


# Get all feedback records
def get_all_feedback():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM feedback
        ORDER BY created_at DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# Get dashboard statistics
def get_dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor()

    # Total feedback
    cursor.execute("SELECT COUNT(*) FROM feedback")
    total = cursor.fetchone()[0]

    # Sentiment statistics
    cursor.execute("""
        SELECT sentiment, COUNT(*)
        FROM feedback
        GROUP BY sentiment
    """)

    sentiment_data = cursor.fetchall()

    sentiments = {
        "Positive": 0,
        "Negative": 0,
        "Neutral": 0
    }

    for row in sentiment_data:
        sentiments[row[0]] = row[1]

    # Category statistics
    cursor.execute("""
        SELECT category, COUNT(*)
        FROM feedback
        GROUP BY category
    """)

    category_data = cursor.fetchall()

    categories = {
        row[0]: row[1] for row in category_data
    }

    conn.close()

    return {
        "total": total,
        "sentiments": sentiments,
        "categories": categories
    }


# Search and filter feedback
def search_feedback(keyword="", category="", sentiment=""):

    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM feedback WHERE 1=1"
    params = []

    # Search by feedback text
    if keyword:
        query += " AND feedback LIKE ?"
        params.append(f"%{keyword}%")

    # Filter by category
    if category:
        query += " AND category = ?"
        params.append(category)

    # Filter by sentiment
    if sentiment:
        query += " AND sentiment = ?"
        params.append(sentiment)

    query += " ORDER BY created_at DESC"

    cursor.execute(query, params)

    records = cursor.fetchall()
    conn.close()

    return records


