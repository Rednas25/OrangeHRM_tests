from contextlib import contextmanager
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

@pytest.fixture
def login_session():
    @contextmanager
    def open_session():
        with webdriver.Chrome() as browser:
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

def pytest_terminal_summary(terminalreporter):
    durations = {}

    for reports in terminalreporter.stats.values():
        for report in reports:
            if isinstance(report, pytest.TestReport):
                durations[report.nodeid] = durations.get(report.nodeid, 0.0) + report.duration

    terminalreporter.write_sep("=", "Total time per test")
    for test_id, seconds in durations.items():
        terminalreporter.write_line(f"{seconds:7.2f} s  {test_id}")