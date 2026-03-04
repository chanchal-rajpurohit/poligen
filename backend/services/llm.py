"""
LLM service — Claude via Anthropic.
Short docs (≤12k chars): single call.
Long docs: map-reduce (chunk → partial summaries → final).
"""
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fastapi import HTTPException

from config import ANTHROPIC_API_KEY, MAX_TOKENS, MODEL_NAME

_SYSTEM_PROMPTS = {
    "en": (
        "You are a legal document assistant. "
        "Summarize the following policy or legal text in English using clear bullet points. "
        "Highlight key rights, obligations, and important clauses. Be concise and accurate."
    ),
    "hi": (
        "आप एक कानूनी दस्तावेज़ सहायक हैं। "
        "निम्नलिखित नीति या कानूनी पाठ को हिंदी में स्पष्ट बुलेट पॉइंट्स के साथ सारांशित करें। "
        "मुख्य अधिकारों, दायित्वों और महत्वपूर्ण खंडों को उजागर करें।"
    ),
    "kn": (
        "ನೀವು ಕಾನೂನು ದಾಖಲೆ ಸಹಾಯಕರು. "
        "ಕೆಳಗಿನ ನೀತಿ ಅಥವಾ ಕಾನೂನು ಪಠ್ಯವನ್ನು ಕನ್ನಡದಲ್ಲಿ ಸ್ಪಷ್ಟ ಬುಲೆಟ್ ಪಾಯಿಂಟ್‌ಗಳೊಂದಿಗೆ ಸಾರಾಂಶ ಮಾಡಿ. "
        "ಮುಖ್ಯ ಹಕ್ಕುಗಳು, ಕಟ್ಟುಪಾಡುಗಳು ಮತ್ತು ಪ್ರಮುಖ ಷರತ್ತುಗಳನ್ನು ಎತ್ತಿ ತೋರಿಸಿ."
    ),
}

_splitter = RecursiveCharacterTextSplitter(chunk_size=3000, chunk_overlap=200)


def get_llm() -> ChatAnthropic:
    if not ANTHROPIC_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="ANTHROPIC_API_KEY not set in .env file.",
        )
    return ChatAnthropic(
        anthropic_api_key=ANTHROPIC_API_KEY,
        model=MODEL_NAME,
        temperature=0.3,
        max_tokens=MAX_TOKENS,
    )


def summarize(text: str, language: str = "en") -> str:
    llm        = get_llm()
    sys_prompt = _SYSTEM_PROMPTS.get(language, _SYSTEM_PROMPTS["en"])

    if len(text) <= 12_000:
        r = llm.invoke([SystemMessage(content=sys_prompt), HumanMessage(content=text)])
        return r.content.strip()

    # Map-reduce for long documents
    chunks = _splitter.split_text(text)[:8]
    partials = []
    for chunk in chunks:
        r = llm.invoke([
            SystemMessage(content="Summarize this section in bullet points. Be concise."),
            HumanMessage(content=chunk),
        ])
        partials.append(r.content.strip())

    combined = "\n\n".join(partials)
    final = llm.invoke([
        SystemMessage(content=sys_prompt + " Combine these partial summaries into one clean final summary."),
        HumanMessage(content=combined),
    ])
    return final.content.strip()
