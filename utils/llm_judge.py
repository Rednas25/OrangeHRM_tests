import base64
import os
from openai import OpenAI
from pydantic import BaseModel, Field


class JudgeVerdict(BaseModel):
    passed: bool = Field(description="Czy zrzut ekranu spełnia wszystkie kryteria akceptacji.")
    score: int = Field(description="Ocena jakości i poprawności widoku w skali 1-5.")
    reasoning: str = Field(description="Zwięzłe uzasadnienie werdyktu.")
    defects: list[str] = Field(default_factory=list, description="Lista wykrytych defektów UI/UX lub błędów.")


class FailureDiagnosis(BaseModel):
    category: str = Field(
        description=(
            "Kategoria błędu: 'APP_ERROR' (błąd 500/serwera), 'TIMEOUT_LOADER' (wolne ładowanie/spinner), "
            "'LOCATOR_OR_UI_CHANGE' (zmiana elementu w UI), 'VIEWPORT_LAYOUT' (problem z rozdzielczością) lub 'OTHER'."
        )
    )
    summary: str = Field(description="Krótka diagnoza dla QA, co widać na ekranie w momencie błędu.")
    suggested_fix: str = Field(description="Sugestia naprawy testu lub zgłoszenia błędu.")


def _get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Brak zmiennej środowiskowej OPENAI_API_KEY wymaganej przez LLM Judge.")
    return OpenAI(api_key=api_key)


def evaluate_ui(screenshot_bytes: bytes, criteria: str) -> JudgeVerdict:
    """Ocenia zrzut ekranu pod kątem kryteriów akceptacji UI/UX."""
    client = _get_client()
    b64_image = base64.b64encode(screenshot_bytes).decode("utf-8")

    response = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        temperature=0.0,
        messages=[
            {
                "role": "system",
                "content": (
                    "Jesteś Senior QA Automation Engineerem testującym system HR (OrangeHRM). "
                    "Oceniasz zrzuty ekranu z testów Selenium. Ignoruj losowe ciągi UUID w nazwach testowych "
                    "(np. 'Manual_Vacancy 8f9a...'). Skup się wyłącznie na podanych kryteriach akceptacji."
                ),
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Kryteria akceptacji:\n{criteria}"},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64_image}"}},
                ],
            },
        ],
        response_format=JudgeVerdict,
    )
    return response.choices[0].message.parsed


def diagnose_test_failure(screenshot_bytes: bytes, test_name: str, error_traceback: str) -> FailureDiagnosis:
    """Analizuje zrzut ekranu z momentu porażki testu Selenium."""
    client = _get_client()
    b64_image = base64.b64encode(screenshot_bytes).decode("utf-8")

    response = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        temperature=0.0,
        messages=[
            {
                "role": "system",
                "content": (
                    "Analizujesz przyczyny porażek testów automatycznych Selenium w aplikacji OrangeHRM. "
                    "Na podstawie zrzutu ekranu oraz fragmentu błędu Pytest określ, co poszło nie tak."
                ),
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"Nazwa testu: {test_name}\nFragment błędu:\n{error_traceback[:1000]}",
                    },
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64_image}"}},
                ],
            },
        ],
        response_format=FailureDiagnosis,
    )
    return response.choices[0].message.parsed
