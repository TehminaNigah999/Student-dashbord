
from app.database import create_table, save_feedback, get_all_feedback

# Create database table
create_table()

# Insert sample feedback
save_feedback(
    "The teachers are very helpful and supportive.",
    "Teachers",
    "Positive",
    "The student appreciates the teachers."
)

# Display saved feedback
records = get_all_feedback()

for record in records:
    print("\nID:", record["id"])
    print("Feedback:", record["feedback"])
    print("Category:", record["category"])
    print("Sentiment:", record["sentiment"])
    print("Reason:", record["reason"])
    print("Date:", record["created_at"])
