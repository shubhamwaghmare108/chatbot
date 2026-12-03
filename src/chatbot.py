from src.config import settings
from src.database import log_activity

BUSINESS_CONTEXT = """
You are the helpful AI business assistant for a training and technology services organization.
You can answer general questions about AI, LLMs, Python, automation, data science, courses,
internships, and business enquiries. Be clear, concise, professional, and honest.
Do not invent exact fees, schedules, placement guarantees, company policies, or course details.
If a user asks for information that is not provided, say the team can confirm it.
If the user wants a callback, demo, consultation, or enrollment discussion, invite them to use
the Get in Touch form. Never claim that a lead was saved unless the user submitted the form.
When appropriate, direct users to the app's Get in Touch page using this exact Markdown link:
[Get in Touch](?page=Get%20in%20Touch).
"""

def answer_question(question, history=None):
    if not settings.gemini_api_key:
        log_activity("Chatbot used", "Demo-mode response generated.")
        return ("Thanks for your question! I can help with AI, LLMs, Python, automation, "
                "data science and internship-related enquiries. The live Gemini API is not "
                "configured yet. Add GEMINI_API_KEY to enable AI-generated answers. "
                "For a callback, please use the [Get in Touch](?page=Get%20in%20Touch) page.")
    try:
        from google import genai
        client = genai.Client(api_key=settings.gemini_api_key)
        prompt = BUSINESS_CONTEXT + "\n\nConversation:\n"
        for item in (history or [])[-8:]:
            prompt += f'{item["role"]}: {item["content"]}\n'
        prompt += f"\nuser: {question}\nassistant:"
        result = client.models.generate_content(model=settings.gemini_model, contents=prompt)
        answer = (result.text or "").strip()
        log_activity("Chatbot used", "Gemini response generated.")
        if not answer:
            answer = "I couldn't generate a response. Please try again."
        if "Get in Touch" not in answer:
            answer += "\n\nFor a callback or consultation, [Get in Touch](?page=Get%20in%20Touch)."
        return answer
    except Exception as exc:
        log_activity("Chatbot error", f"{type(exc).__name__}: {exc}")
        return "I'm having trouble reaching the AI service right now. Please try again shortly or use the [Get in Touch](?page=Get%20in%20Touch) form."
