
from pathlib import Path
import csv
import io

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from app.sentiment import analyze_sentiment

from app.database import (
    create_table,
    save_feedback,
    get_all_feedback,
    get_dashboard_stats,
    search_feedback
)


# ==========================================
# 1. APPLICATION SETUP
# ==========================================

app = FastAPI(title="Student Feedback Analyzer")

BASE_DIR = Path(__file__).resolve().parent

TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

# Create static folder if it does not exist
STATIC_DIR.mkdir(parents=True, exist_ok=True)

templates = Jinja2Templates(
    directory=str(TEMPLATE_DIR)
)

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)


# ==========================================
# 2. DATABASE STARTUP
# ==========================================

@app.on_event("startup")
def startup():
    create_table()


# ==========================================
# 3. HELPER FUNCTION FOR DASHBOARD
# ==========================================

def get_dashboard_data():

    stats = get_dashboard_stats()
    records = get_all_feedback()

    return {
        "stats": stats,
        "records": records,
        "keyword": "",
        "selected_category": "",
        "selected_sentiment": ""
    }


# ==========================================
# 4. HOME PAGE - ADMIN DASHBOARD
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    context = get_dashboard_data()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context=context
    )


# ==========================================
# 5. STUDENT FEEDBACK FORM
# ==========================================

@app.get("/form", response_class=HTMLResponse)
async def feedback_form(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ==========================================
# 6. SUBMIT STUDENT FEEDBACK
# ==========================================

@app.post("/submit", response_class=HTMLResponse)
async def submit_feedback(
    request: Request,
    feedback: str = Form(...),
    category: str = Form(...)
):

    try:

        # Check empty feedback
        feedback = feedback.strip()

        if not feedback:
            raise ValueError("Please enter your feedback.")

        # AI sentiment analysis
        result = analyze_sentiment(feedback)

        # Save feedback in SQLite database
        save_feedback(
            feedback,
            category,
            result["sentiment"],
            result["reason"]
        )

        # Show analysis result
        return templates.TemplateResponse(
            request=request,
            name="result.html",
            context={
                "feedback": feedback,
                "category": category,
                "sentiment": result["sentiment"],
                "reason": result["reason"]
            }
        )

    except Exception as error:

        return templates.TemplateResponse(
            request=request,
            name="result.html",
            context={
                "error": str(error)
            }
        )


# ==========================================
# 7. VIEW ALL FEEDBACK AS JSON
# ==========================================

@app.get("/feedback")
async def view_feedback():

    records = get_all_feedback()

    return [
        dict(record)
        for record in records
    ]


# ==========================================
# 8. ADMIN DASHBOARD
# ==========================================

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):

    context = get_dashboard_data()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context=context
    )


# ==========================================
# 9. SEARCH AND FILTER FEEDBACK
# ==========================================

@app.get("/dashboard/search", response_class=HTMLResponse)
async def dashboard_search(
    request: Request,
    keyword: str = "",
    category: str = "",
    sentiment: str = ""
):

    stats = get_dashboard_stats()

    records = search_feedback(
        keyword=keyword,
        category=category,
        sentiment=sentiment
    )

    context = {
        "stats": stats,
        "records": records,
        "keyword": keyword,
        "selected_category": category,
        "selected_sentiment": sentiment
    }

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context=context
    )


# ==========================================
# 10. EXPORT FEEDBACK TO CSV
# ==========================================

@app.get("/export")
async def export_feedback():

    records = get_all_feedback()

    output = io.StringIO()

    writer = csv.writer(output)

    # CSV headings
    writer.writerow([
        "ID",
        "Feedback",
        "Category",
        "Sentiment",
        "AI Explanation",
        "Date"
    ])

    # Add database records
    for item in records:

        writer.writerow([
            item["id"],
            item["feedback"],
            item["category"],
            item["sentiment"],
            item["reason"],
            item["created_at"]
        ])

    # Support Excel UTF-8
    csv_content = "\ufeff" + output.getvalue()

    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition":
            "attachment; filename=student_feedback.csv"
        }
    )


# ==========================================
# 11. HEALTH CHECK
# ==========================================

@app.get("/health")
async def health_check():

    return {
        "status": "running",
        "application": "Student Feedback Analyzer"
    }
