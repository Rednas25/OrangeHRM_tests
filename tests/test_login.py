import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

def test_ft_a01_successful_login(driver):
    wait = WebDriverWait(driver, 15)

    wait.until(EC.element_to_be_clickable((By.NAME, "username"))).send_keys("Admin")
    wait.until(EC.element_to_be_clickable((By.NAME, "password"))).send_keys("admin123")

    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    dashboard = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h6[normalize-space()='Dashboard']")
        ),
        message="Dashboard heading was not visible after  login.",
    )
    assert dashboard.text == "Dashboard"

def test_ft_a02_login_with_incorrect_password(driver):
    wait = WebDriverWait(driver, 15)

    wait.until(EC.element_to_be_clickable((By.NAME, "username"))).send_keys("Admin")
    wait.until(EC.element_to_be_clickable((By.NAME, "password"))).send_keys("Wrong_password123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    error_message = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".oxd-alert-content-text")),
        message="Login error message was not visible.",
    )

    assert error_message.text == "Invalid credentials"
    assert driver.find_element(By.NAME, "username").is_displayed()

@pytest.mark.parametrize(
    ("filled_field", "value", "empty_field"),
    [
        pytest.param("password", "admin123", "username", id="FT-A03-empty-username"),
        pytest.param("username", "Admin", "password", id="FT-A04-empty-password"),
    ],
)
def test_login_with_required_field_empty(driver, filled_field, value, empty_field):
    wait = WebDriverWait(driver, 15)

    wait.until(EC.element_to_be_clickable((By.NAME, filled_field))).send_keys(value)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    error_locator = (
        By.XPATH,
        f"//input[@name='{empty_field}']"
        "/ancestor::div[contains(@class, 'oxd-input-group')][1]"
        "//span[contains(@class, 'oxd-input-field-error-message')]",
    )
    error_message = wait.until(
        EC.visibility_of_element_located(error_locator),
        message=f"Required field message was not visible for {empty_field}.",
    )
    assert error_message.text == "Required"

def test_ft_a05_logout_requires_login_to_access_dashboard(logged_in_driver, llm_judge):
    driver = logged_in_driver
    wait = WebDriverWait(driver, 15)
    dashboard_url = driver.current_url

    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".oxd-userdropdown-tab"))).click()
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Logout"))).click()
    wait.until(EC.visibility_of_element_located((By.NAME, "username")))

    driver.get(dashboard_url)
    wait.until(EC.url_contains("/auth/login"), message="Expected a redirect to the login page.")
    assert wait.until(EC.visibility_of_element_located((By.NAME, "username"))).is_displayed()
    llm_judge(
        driver,
        """
        1. Widoczny jest wyłącznie ekran logowania OrangeHRM (pola Username, Password i przycisk Login).
        2. Brak jakichkolwiek elementów z panelu administracyjnego (bocznego menu, paska użytkownika, widgetów Dashboardu).
        3. Pola formularza logowania są puste (brak zapisanych danych z poprzedniej sesji).
        """
    )