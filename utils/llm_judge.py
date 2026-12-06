import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

MODEL_NAME = "gemini-3.5-flash-lite"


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


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Brak zmiennej środowiskowej GEMINI_API_KEY wymaganej przez LLM Judge.")
    return genai.Client(api_key=api_key)


def evaluate_ui(screenshot_bytes: bytes, criteria: str) -> JudgeVerdict:
    """Ocenia zrzut ekranu pod kątem kryteriów akceptacji UI/UX."""
    client = _get_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(data=screenshot_bytes, mime_type="image/png"),
            f"Kryteria akceptacji do weryfikacji:\n{criteria}",
        ],
        config=types.GenerateContentConfig(
            system_instruction=(
                "Jesteś Senior QA Automation Engineerem testującym system HR (OrangeHRM). "
                "Oceniasz zrzuty ekranu z testów Selenium. Ignoruj losowe ciągi UUID w nazwach testowych "
                "(np. 'Manual_Vacancy 8f9a...'). Skup się wyłącznie na podanych kryteriach akceptacji."
            ),
            temperature=0.0,
            response_mime_type="application/json",
            response_schema=JudgeVerdict,
        ),
    )
    return response.parsed


def diagnose_test_failure(screenshot_bytes: bytes, test_name: str, error_traceback: str) -> FailureDiagnosis:
    """Analizuje zrzut ekranu z momentu porażki testu Selenium."""
    client = _get_client()

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(data=screenshot_bytes, mime_type="image/png"),
            f"Nazwa testu: {test_name}\nFragment błędu:\n{error_traceback[-1500]}",
        ],
        config=types.GenerateContentConfig(
            system_instruction=(
                "Analizujesz przyczyny porażek testów automatycznych Selenium w aplikacji OrangeHRM. "
                "Na podstawie zrzutu ekranu oraz fragmentu błędu Pytest określ, co poszło nie tak."
            ),
            temperature=0.0,
            response_mime_type="application/json",
            response_schema=FailureDiagnosis,
        ),
    )
    return response.parsed