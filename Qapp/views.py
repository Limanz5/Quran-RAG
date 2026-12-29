from django.shortcuts import render
from django.http import JsonResponse
import json
from django.views.decorators.http import require_POST
import logging
from notebooks.main import answer_question

def home(request):
    return render(request, "index.html")


logger = logging.getLogger(__name__)
MAX_QUESTION_LENGTH = 2000


def qai_page(request):
    return render(request, "qbot.html")


@require_POST
def qai_ask(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid request."}, status=400)

    question = (data.get("question") or "").strip()
    if not question:
        return JsonResponse({"error": "Please type a question."}, status=400)
    if len(question) > MAX_QUESTION_LENGTH:
        return JsonResponse(
            {"error": f"Questions can be up to {MAX_QUESTION_LENGTH} characters."},
            status=400,
        )

    try:
        html = answer_question(question)
    except Exception:
        logger.exception("QAI failed")
        return JsonResponse(
            {"error": "Something went wrong while answering. Please try again."},
            status=502,
        )
    return JsonResponse({"answer": html})


def quran_view(request):
    return render(request, "quran.html")
