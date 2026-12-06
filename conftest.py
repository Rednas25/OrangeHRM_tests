from contextlib import contextmanager
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.llm_judge import diagnose_test_failure, evaluate_ui


def pytest_addoption(parser):
    parser.addoption(
        "--llm-judge",
        action="store_true",
        default=False,
        help="Włącza weryfikację UI oraz automatyczną diagnozę błędów przez LLM-as-a-judge.",
    )


@pytest.fixture
def login_session(request):
    @contextmanager
    def open_session():
        with webdriver.Chrome() as browser:
            request.node._last_browser = browser
            browser.get("https://opensource-demo.orangehrmlive.com/")
            yield browser

    return open_session


@pytest.fixture
def driver(login_session):
    with login_session() as browser:
        yield browser


@pytest.fixture
def logged_in_driver(driver):
    wait = WebDriverWait(driver, 15)
    wait.until(EC.element_to_be_clickable((By.NAME, "username"))).send_keys("Admin")
    wait.until(EC.element_to_be_clickable((By.NAME, "password"))).send_keys("admin123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    wait.until(EC.visibility_of_element_located(
        (By.XPATH, "//h6[normalize-space()='Dashboard']")
    ))
    return driver


@pytest.fixture
def llm_judge(request):
    enabled = request.config.getoption("--llm-judge")

    def _assert_ui(browser, criteria: str):
        if not enabled:
            return
        screenshot = browser.get_screenshot_as_png()
        verdict = evaluate_ui(screenshot, criteria)
        assert verdict.passed, (
            f"LLM Judge odrzucił widok (ocena: {verdict.score}/5).\n"
            f"Powód: {verdict.reasoning}\n"
            f"Defekty: {verdict.defects}"
        )

    return _assert_ui


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed and item.config.getoption("--llm-judge"):
        browser = (
            item.funcargs.get("logged_in_driver")
            or item.funcargs.get("driver")
            or getattr(item, "_last_browser", None)
        )
        if browser:
            try:
                screenshot = browser.get_screenshot_as_png()
                diagnosis = diagnose_test_failure(screenshot, item.name, report.longreprtext)
                report.sections.append((
                    "LLM Judge Failure Diagnosis",
                    f"Kategoria: {diagnosis.category}\n"
                    f"Diagnoza: {diagnosis.summary}\n"
                    f"Sugestia: {diagnosis.suggested_fix}",
                ))
            except Exception as exc:
                report.sections.append(("LLM Judge Failure Diagnosis", f"Błąd sędziego: {exc}"))
