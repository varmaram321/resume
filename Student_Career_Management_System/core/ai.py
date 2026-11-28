import os
from django.conf import settings

def generate_ai_text(task, context, user_prompt=""):
    """Gemini-powered helper. Falls back gracefully when no key/network is available."""
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return fallback_text(task, context, user_prompt), "fallback"
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        prompt = f"""
You are CareerCompass, a careful student career and resume assistant.
Use only facts present in the student data. Never invent qualifications, metrics,
certifications, internships, employers, awards, or project outcomes. If details are
missing, use a placeholder or ask a question. Write clear, ATS-aware professional English.
Task: {task}
Student data: {context}
User request: {user_prompt}
Return a useful answer with concise headings or bullets where appropriate.
"""
        response = client.models.generate_content(model=model, contents=prompt)
        result = (response.text or "").strip()
        if not result: raise ValueError("The AI returned an empty response.")
        return result, "gemini"
    except Exception as exc:
        return fallback_text(task, context, user_prompt) + f"\n\n[AI service unavailable: {type(exc).__name__}. You can retry after checking your API key and connection.]", "fallback"

def fallback_text(task, context, user_prompt=""):
    if "summary" in task.lower() or "profile" in task.lower():
        return "Motivated student with an interest in building practical skills and applying academic knowledge to real-world projects. Add your strongest skills, relevant coursework, and one verified project achievement to make this summary more specific."
    if "template" in task.lower():
        return "Recommended starting point: a clean, single-column ATS-friendly template. It is easy to scan and works well for internships and entry-level roles. Choose a creative layout only when applying to a design-focused role."
    if "keyword" in task.lower() or "ats" in task.lower():
        return "Use exact skills and tools from the job description only when you genuinely have them. Add relevant keywords naturally to your Skills and Project sections; do not keyword-stuff."
    if "project" in task.lower():
        return "Start with an action verb, explain what you built, name the technologies you actually used, and describe the verified result. Example: 'Developed a [project type] using [tools] to [purpose].'"
    return "I can help improve this content. Add your target role, relevant skills, projects, and any measurable results so the guidance can be more specific. " + (user_prompt or "")
