from uuid import uuid4

import pytest
import sys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
SELECT_ALL = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL


JOB_TITLE = "QA Engineer"
OTHER_JOB_TITLE = "Software Engineer"

RECORDS_COUNTER = (By.XPATH, "//span[contains(., 'Records Found') or contains(., 'Record Found')]")
VACANCY_NAME_INPUT = (By.XPATH, "//label[.='Vacancy Name']/following::input[1]")
SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
ADD_BUTTON = (By.XPATH, "//button[contains(., 'Add')]")
FORM_LOADER = (By.CSS_SELECTOR, ".oxd-form-loader")
TOAST = (
    By.XPATH,
    "//div[contains(concat(' ', normalize-space(@class), ' '), ' oxd-toast ')][contains(., 'Success')]"
)

ADDED_URL = r"/recruitment/addJobVacancy/\d+"
UPDATED_URL = r"/recruitment/viewJobVacancy"

def clear_and_type(element, text: str):
    current = element.get_property("value") or ""
    if current:
        element.send_keys(Keys.END)
        element.send_keys(Keys.BACKSPACE * len(current))
    element.send_keys(text)
def row_locator(name):
    return (By.XPATH, f"//*[@role='row'][.//*[@role='cell' and .='{name}']]")


def open_vacancies(wait):
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Recruitment"))).click()
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Vacancies"))).click()
    wait.until(EC.visibility_of_element_located(RECORDS_COUNTER))


def select_dropdown_option(wait, label, option):
    dropdown = (
        By.XPATH,
        f"//label[.='{label}']/following::div[contains(@class, 'oxd-select-text')][1]"
    )
    wait.until(EC.element_to_be_clickable(dropdown)).click()
    wait.until(EC.element_to_be_clickable(
        (By.XPATH, f"//div[@role='listbox']//span[normalize-space()='{option}']")
    )).click()


def select_hiring_manager(wait):
    wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//input[@placeholder='Type for hints...']")
    )).send_keys("a")

    def first_suggestion(driver):
        for option in driver.find_elements(By.CSS_SELECTOR, ".oxd-autocomplete-option span"):
            if option.is_displayed() and option.text and not option.text.startswith(
                ("Searching", "No Records")
            ):
                return option
        return False

    wait.until(first_suggestion).click()


def fill_vacancy_form(wait, name, job_title):
    wait.until(EC.element_to_be_clickable(ADD_BUTTON)).click()

    name_input = wait.until(EC.element_to_be_clickable(VACANCY_NAME_INPUT))
    if name:
        name_input.send_keys(name)

    select_dropdown_option(wait, "Job Title", job_title)
    select_hiring_manager(wait)


def submit_and_wait(wait, done_url=None):
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".oxd-toast")))
    wait.until(EC.invisibility_of_element_located(FORM_LOADER))
    wait.until(EC.element_to_be_clickable(SUBMIT_BUTTON)).click()

    condition = EC.visibility_of_element_located(TOAST)
    if done_url:
        condition = EC.any_of(EC.url_matches(done_url), condition)

    wait.until(condition, message="Vacancy save was not confirmed.")


def add_vacancy(wait, name, job_title):
    fill_vacancy_form(wait, name, job_title)
    submit_and_wait(wait, ADDED_URL)


def reopen_list(driver, wait, list_url):
    driver.get(list_url)
    wait.until(EC.visibility_of_element_located(RECORDS_COUNTER))


def delete_vacancy(wait, name):
    row = row_locator(name)[1]
    delete_button = (
        By.XPATH,
        f"{row}//button[.//i[contains(@class, 'bi-trash')]]"
    )

    wait.until(EC.element_to_be_clickable(delete_button)).click()
    wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[contains(., 'Yes, Delete')]")
    )).click()
    wait.until(EC.invisibility_of_element_located(row_locator(name)))


@pytest.fixture
def new_vacancy_name(logged_in_driver):
    wait = WebDriverWait(logged_in_driver, 15)
    open_vacancies(wait)
    list_url = logged_in_driver.current_url
    created_names = []

    def factory():
        name = f"Manual_Vacancy {uuid4().hex}"
        created_names.append(name)
        return name

    yield factory

    reopen_list(logged_in_driver, wait, list_url)

    for name in created_names:
        if logged_in_driver.find_elements(*row_locator(name)):
            delete_vacancy(wait, name)


def test_ft_d01_add_vacancy(logged_in_driver, new_vacancy_name):
    wait = WebDriverWait(logged_in_driver, 15)
    list_url = logged_in_driver.current_url
    name = new_vacancy_name()

    add_vacancy(wait, name, JOB_TITLE)
    reopen_list(logged_in_driver, wait, list_url)

    row = wait.until(EC.visibility_of_element_located(row_locator(name)))
    assert JOB_TITLE in [cell.text for cell in row.find_elements(By.CSS_SELECTOR, "[role='cell']")]


def test_ft_d02_vacancy_name_is_required(logged_in_driver,llm_judge):
    wait = WebDriverWait(logged_in_driver, 15)
    open_vacancies(wait)

    fill_vacancy_form(wait, "", JOB_TITLE)
    submit_and_wait_validation = (
        wait.until(EC.invisibility_of_element_located(FORM_LOADER)),
        wait.until(EC.element_to_be_clickable(SUBMIT_BUTTON)).click()
    )

    error = wait.until(EC.visibility_of_element_located((
        By.XPATH,
        "//div[contains(@class, 'oxd-input-group')][.//label[.='Vacancy Name']]"
        "//span[contains(@class, 'oxd-input-field-error-message')]"
    )))

    assert error.text == "Required"
    assert "/recruitment/addJobVacancy" in logged_in_driver.current_url
    llm_judge(
        logged_in_driver,
        """
        1. Formularz 'Add Vacancy' pozostaje otwarty (brak zapisu).
        2. Pod polem 'Vacancy Name' widoczny jest czerwony komunikat błędu 'Required'.
        3. Pola 'Job Title' oraz 'Hiring Manager' są wypełnione poprawnie bez błędów walidacji.
        """
    )

def test_ft_d03_filter_vacancies_by_job_title(logged_in_driver, new_vacancy_name):
    wait = WebDriverWait(logged_in_driver, 15)
    list_url = logged_in_driver.current_url

    prepared = new_vacancy_name()
    control = new_vacancy_name()

    add_vacancy(wait, prepared, JOB_TITLE)
    reopen_list(logged_in_driver, wait, list_url)

    add_vacancy(wait, control, OTHER_JOB_TITLE)
    reopen_list(logged_in_driver, wait, list_url)

    wait.until(EC.visibility_of_element_located(row_locator(control)))

    select_dropdown_option(wait, "Job Title", JOB_TITLE)
    wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[normalize-space()='Search']")
    )).click()

    wait.until(EC.visibility_of_element_located(row_locator(prepared)))
    wait.until(EC.invisibility_of_element_located(row_locator(control)))

    assert not logged_in_driver.find_elements(*row_locator(control))


def test_ft_d04_rename_vacancy(logged_in_driver, new_vacancy_name):
    wait = WebDriverWait(logged_in_driver, 15)
    list_url = logged_in_driver.current_url

    original = new_vacancy_name()
    updated = new_vacancy_name()

    add_vacancy(wait, original, JOB_TITLE)
    reopen_list(logged_in_driver, wait, list_url)

    edit_button = (
        By.XPATH,
        f"{row_locator(original)[1]}//button[.//i[contains(@class, 'bi-pencil-fill')]]"
    )
    wait.until(EC.element_to_be_clickable(edit_button)).click()

    wait.until(EC.text_to_be_present_in_element_value(VACANCY_NAME_INPUT, original))
    name_input = wait.until(EC.element_to_be_clickable(VACANCY_NAME_INPUT))

    clear_and_type(name_input, updated)

    assert name_input.get_property("value") == updated

    submit_and_wait(wait, UPDATED_URL)
    reopen_list(logged_in_driver, wait, list_url)

    wait.until(EC.visibility_of_element_located(row_locator(updated)))
    assert not logged_in_driver.find_elements(*row_locator(original))