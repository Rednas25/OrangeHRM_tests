from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

def test_tf_a01_successful_login(driver):
    wait = WebDriverWait(driver, 15)

    username = wait.until(EC.element_to_be_clickable((By.NAME, "username")))
    username.send_keys("Admin")
    password = driver.find_element(By.NAME, "password")
    password.send_keys("admin123")

    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    dashboard = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//h6[normalize-space()='Dashboard']")
        ),
        message="Dashboard heading was not visible after  login.",
    )
    assert dashboard.text == "Dashboard"