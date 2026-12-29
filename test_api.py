
from app.sentiment import analyze_sentiment

# Test student feedback
feedback_list = [
    "The teachers are very helpful and supportive.",
    "The university facilities are very poor.",
    "The library opens at 9 AM."
]

# Analyze each feedback
for feedback in feedback_list:

    print("\n-----------------------------")

    print("Feedback:", feedback)

    try:

        result = analyze_sentiment(feedback)

        print("Sentiment:", result["sentiment"])
        print("Reason:", result["reason"])

    except Exception as error:

        print("Error:", error)
