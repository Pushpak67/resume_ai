from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm, ResumeForm
from .models import Resume

import os
import json
import PyPDF2

from dotenv import load_dotenv
from google import genai


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(
    api_key=GEMINI_API_KEY
)


def extract_pdf_text(pdf_file):

    text = ""

    try:
        reader = PyPDF2.PdfReader(pdf_file)

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    except Exception as e:
        print("PDF Error:", e)

    return text


def analyze_resume_text(text):

    result = []

    text = text.lower()

    if "python" in text:
        result.append("✔ Python Skill Found")
    else:
        result.append("✘ Add Python Skill")

    if "django" in text:
        result.append("✔ Django Found")
    else:
        result.append("✘ Add Django Skill")

    if "project" in text:
        result.append("✔ Projects Section Found")
    else:
        result.append("✘ Add Projects Section")

    if "experience" in text:
        result.append("✔ Experience Section Found")
    else:
        result.append("✘ Add Experience Section")

    return "\n".join(result)


def register_view(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect("dashboard")

    else:

        form = RegisterForm()

    return render(
        request,
        "register.html",
        {"form": form}
    )


def login_view(request):

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            login(request, user)

            return redirect("dashboard")

    else:

        form = AuthenticationForm()

    return render(
        request,
        "login.html",
        {"form": form}
    )


def logout_view(request):

    logout(request)

    return redirect("login")


@login_required
def dashboard_view(request):

    resumes = Resume.objects.filter(
        user=request.user
    ).order_by("-id")

    return render(
        request,
        "dashboard.html",
        {
            "resumes": resumes
        }
    )


@login_required
def upload_resume(request):

    if request.method == "POST":

        form = ResumeForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            resume = form.save(commit=False)

            resume.user = request.user

            pdf_file = request.FILES["file"]

            extracted_text = extract_pdf_text(
                pdf_file
            )

            resume.extracted_text = extracted_text

            resume.analysis = analyze_resume_text(
                extracted_text
            )

            resume.save()

            return redirect(
                "analyze_resume",
                resume_id=resume.id
            )

    else:

        form = ResumeForm()

    return render(
        request,
        "upload_resume.html",
        {
            "form": form
        }
    )


@login_required
def analyze_resume(request, resume_id):

    resume = get_object_or_404(
        Resume,
        id=resume_id,
        user=request.user
    )

    resume_text = resume.extracted_text

    if not resume_text:

        try:

            with open(
                resume.file.path,
                "rb"
            ) as pdf_file:

                resume_text = extract_pdf_text(
                    pdf_file
                )

        except Exception as e:

            return render(
                request,
                "analysis.html",
                {
                    "resume": resume,
                    "analysis": {
                        "ats_score": 0,
                        "skills_match": 0,
                        "keyword_match": 0,
                        "resume_quality": 0,
                        "summary": str(e),
                        "suggestions": [
                            "Unable to read PDF"
                        ]
                    }
                }
            )

    try:

        prompt = f"""
You are a professional ATS Resume Analyzer.

Analyze the resume and return ONLY valid JSON.

{{
    "ats_score": 85,
    "skills_match": 80,
    "keyword_match": 75,
    "resume_quality": 90,
    "content_quality": 88,
    "formatting": 82,
    "skills_relevance": 90,
    "experience_level": 75,
    "readability": 87,
    "summary": "Professional summary",
    "suggestions": [
        "Add measurable achievements",
        "Improve ATS keywords",
        "Add more projects"
    ]
}}

Resume:

{resume_text}
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        result_text = response.text.strip()

        result_text = result_text.replace(
            "```json",
            ""
        )

        result_text = result_text.replace(
            "```",
            ""
        )

        analysis = json.loads(
            result_text
        )

    except Exception as e:

        analysis = {
            "ats_score": 0,
            "skills_match": 0,
            "keyword_match": 0,
            "resume_quality": 0,
             "content_quality": 0,
             "formatting": 0,
             "skills_relevance": 0,
            "experience_level": 0,
            "readability": 0,
            "summary": f"Gemini Error: {str(e)}",
            "suggestions": [
                "Check Gemini API Key",
                "Check Internet Connection",
                "Try Again"
            ]
        }

    return render(
        request,
        "analysis.html",
        {
            "resume": resume,
            "analysis": analysis
        }
    )
