from statistics import median
from time import perf_counter
import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


USERNAME = (By.NAME, "username")
PASSWORD = (By.NAME, "password")
SUBMIT = (By.CSS_SELECTOR, "button[type='submit']")
DASHBOARD = (By.XPATH, "//h6[normalize-space()='Dashboard']")


def login_controls(driver):
    wait = WebDriverWait(driver, 15)
    return [wait.until(EC.element_to_be_clickable(locator))
            for locator in (USERNAME, PASSWORD, SUBMIT)]


def test_nf_01_login_time(login_session):
    times = []
    for attempt in range(1, 6):
        with login_session() as driver:
            username, password, submit = login_controls(driver)
            if attempt == 1:
                print("Chrome", driver.capabilities["browserVersion"], driver.current_url)
                print("Footer:", [e.text for e in driver.find_elements(By.CSS_SELECTOR, ".orangehrm-copyright-wrapper")])
            username.send_keys("Admin")
            password.send_keys("admin123")
            wait = WebDriverWait(driver, 15, poll_frequency=0.1)
            start = perf_counter()
            submit.click()
            try:
                wait.until(EC.visibility_of_element_located(DASHBOARD))
            except TimeoutException:
                print(f"Trial {attempt}: Dashboard timeout")
                continue
            elapsed = perf_counter() - start
            print(f"Trial {attempt}: {elapsed:.4f} s")
            assert elapsed <= 15, "Dashboard detected after the 15 s deadline"
            times.append(elapsed)
    assert len(times) == 5, "Five completed logins required"
    print(f"Median: {median(times):.4f} s")
    assert median(times) <= 3.0


def test_nf_02_keyboard_login(driver):
    controls = login_controls(driver)
    keyboard = ActionChains(driver)
    for index, target in enumerate(controls):
        seen = set()
        while True:
            active = driver.switch_to.active_element
            print("Focus:", active.tag_name, active.get_attribute("name") or active.text[:30])
            if active == target:
                break
            assert active not in controls[index + 1:], "Login controls reached out of order"
            assert active.id not in seen, "Focus cycle before target"
            seen.add(active.id)
            keyboard.send_keys(Keys.TAB).perform()
        if index < 2:
            value = ("Admin", "admin123")[index]
            keyboard.send_keys(value).perform()
            assert active.get_property("value") == value
            keyboard.send_keys(Keys.TAB).perform()
    keyboard.send_keys(Keys.ENTER).perform()
    WebDriverWait(driver, 15).until(EC.visibility_of_element_located(DASHBOARD))


@pytest.mark.parametrize("width", [360, 1280])
def test_nf_03_login_viewport(driver, width,llm_judge):
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
        "width": width, "height": 800, "deviceScaleFactor": 1, "mobile": False,
    })
    driver.refresh()
    controls = login_controls(driver)
    dimensions = driver.execute_script("""
        const page = document.documentElement;
        return [innerWidth, innerHeight, page.scrollWidth, page.clientWidth, scrollX];
    """)
    print("Viewport width, height, content width, available width, scrollX:", dimensions)
    actual_width, height, content, available, offset = dimensions
    assert (actual_width, height) == (width, 800)
    assert content <= available and offset == 0
    for control in controls:
        left, right = driver.execute_script("""
            const rect = arguments[0].getBoundingClientRect();
            return [rect.left, rect.right];
        """, control)
        assert 0 <= left < right <= available
    for field, value in zip(controls[:2], ("Admin", "admin123")):
        field.click()
        assert driver.execute_script("return scrollX") == 0
        field.send_keys(value)
        assert field.get_property("value") == value
        assert driver.execute_script("return scrollX") == 0
    llm_judge(
        driver,
        f"""
        1. Strona logowania OrangeHRM jest poprawnie wyrenderowana dla szerokości ekranu {width}px.
        2. Pola 'Username' i 'Password' są wypełnione, a hasło jest zamaskowane kropkami/gwiazdkami.
        3. Przycisk 'Login' jest w pełni widoczny i nie wychodzi poza krawędź ekranu.
        4. Żadne teksty, ikony ani logo nie nachodzą na siebie.
        """
    )
    controls[2].click()
    WebDriverWait(driver, 15).until(EC.visibility_of_element_located(DASHBOARD))


def test_nf_04_password_masking(driver, llm_judge):
    field = WebDriverWait(driver, 15).until(EC.element_to_be_clickable(PASSWORD))
    sample = "NF04-Proba-7x"
    assert field.get_property("type") == "password"
    assert field.get_property("value") == ""
    field.click()
    field.send_keys(sample)
    form = field.find_element(By.XPATH, "./ancestor::form[1]")
    for stage in ("typing", "blur"):
        if stage == "blur":
            field.send_keys(Keys.TAB)
            assert driver.switch_to.active_element != field
        assert field.get_property("value") == sample, stage
        assert field.get_property("type") == "password", stage
        assert sample not in form.get_property("innerText"), stage
    llm_judge(
        driver,
        f"""
        1. Pole 'Password' jest wypełnione, ale znaki są całkowicie zamaskowane (widoczne są wyłącznie kropki lub gwiazdki).
        2. Nigdzie na ekranie (ani w polu hasła, ani w podpowiedziach) nie jest widoczny jawny tekst '{sample}'.
        """
    )