from uuid import uuid4

import pytest
import sys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
SELECT_ALL = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL

RECORDS_COUNTER = (By.XPATH, "//span[contains(., 'Records Found') or contains(., 'Record Found')]")
EMPLOYEE_ID_INPUT = (By.XPATH, "//label[.='Employee Id']/following::input[1]")
SUBMIT_BUTTON = (By.CSS_SELECTOR, "button[type='submit']")
PERSONAL_DETAILS_SAVE = (By.XPATH, "//h6[normalize-space()='Personal Details']/following::button[@type='submit'][1]")
TABLE_ROWS = (By.CSS_SELECTOR, ".oxd-table-body [role='row']")
FORM_LOADER = (By.CSS_SELECTOR, ".oxd-form-loader")

def clear_and_type(element, text: str):
    current = element.get_property("value") or ""
    if current:
        element.send_keys(Keys.END)
        element.send_keys(Keys.BACKSPACE * len(current))
    element.send_keys(text)

def click_save(wait, locator=None):
    wait.until(EC.invisibility_of_element_located(FORM_LOADER))
    wait.until(EC.element_to_be_clickable(locator or SUBMIT_BUTTON)).click()


def row_locator(cell_text):
    return (By.XPATH, f"//*[@role='row'][.//*[@role='cell' and .='{cell_text}']]")


def new_employee_id():
    return f"{uuid4().int % 10**9:09d}"


def open_pim(wait):
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "PIM"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]")))
    wait.until(EC.visibility_of_element_located(RECORDS_COUNTER))


def add_employee(wait, employee, include_last_name=True):
    """Fill the Add Employee form and press Save."""
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]"))).click()
    wait.until(EC.element_to_be_clickable((By.NAME, "firstName"))).send_keys(employee["first_name"])
    if include_last_name:
        wait.until(EC.element_to_be_clickable((By.NAME, "lastName"))).send_keys(employee["last_name"])

    id_input = wait.until(EC.element_to_be_clickable(EMPLOYEE_ID_INPUT))
    wait.until(lambda d: d.find_element(*EMPLOYEE_ID_INPUT).get_property("value") != "")
    clear_and_type(id_input, employee["employee_id"])
    assert id_input.get_property("value") == employee["employee_id"]

    click_save(wait)

def search_by_employee_id(wait, employee_id):
    wait.until(
        EC.element_to_be_clickable(EMPLOYEE_ID_INPUT),
        message="Employee Id filter input was not clickable in the PIM list.",
    ).send_keys(employee_id)
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Search']")),
        message="Search button was not clickable in the PIM list.",
    ).click()
    wait.until(
        EC.any_of(
            EC.text_to_be_present_in_element(RECORDS_COUNTER, "(1) Record Found"),
            EC.text_to_be_present_in_element(RECORDS_COUNTER, "No Records Found"),
        ),
        message=f"Search results were not refreshed for Employee Id {employee_id}.",
    )


def submit_and_wait_for_toast(wait, submit_locator, text="Successfully"):
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".oxd-toast")))
    click_save(wait, submit_locator)
    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//div[contains(@class, 'oxd-toast')][contains(., '{text}')]")
        ),
        message=f"Toast '{text}' was not visible after saving.",
    )


def delete_employee(wait, employee_id):
    row_xpath = row_locator(employee_id)[1]
    delete_button = (By.XPATH, f"{row_xpath}//button[.//i[contains(@class, 'bi-trash')]]")
    confirm_button = (By.XPATH, "//button[contains(., 'Yes, Delete')]")

    wait.until(EC.element_to_be_clickable(delete_button)).click()
    wait.until(EC.element_to_be_clickable(confirm_button)).click()
    wait.until(EC.invisibility_of_element_located((By.XPATH, row_xpath)))


@pytest.fixture
def temporary_employee(logged_in_driver):
    wait = WebDriverWait(logged_in_driver, 15)
    open_pim(wait)

    list_url = logged_in_driver.current_url
    employee = {
        "first_name": "Manual",
        "last_name": f"Tester{uuid4().hex[:8]}",
        "employee_id": new_employee_id(),
    }

    yield employee

    logged_in_driver.get(list_url)
    wait.until(EC.visibility_of_element_located(RECORDS_COUNTER))
    search_by_employee_id(wait, employee["employee_id"])

    if logged_in_driver.find_elements(*row_locator(employee["employee_id"])):
        delete_employee(wait, employee["employee_id"])


def test_ft_c01_add_employee(logged_in_driver, temporary_employee):
    wait = WebDriverWait(logged_in_driver, 15)
    employee = temporary_employee

    add_employee(wait, employee)

    wait.until(EC.url_contains("/pim/viewPersonalDetails"), message="Employee profile was not opened after saving.")
    wait.until(EC.text_to_be_present_in_element_value((By.NAME, "firstName"), employee["first_name"]))
    wait.until(EC.text_to_be_present_in_element_value(EMPLOYEE_ID_INPUT, employee["employee_id"]))

    assert logged_in_driver.find_element(By.NAME, "firstName").get_property("value") == employee["first_name"]
    assert logged_in_driver.find_element(By.NAME, "lastName").get_property("value") == employee["last_name"]
    assert logged_in_driver.find_element(*EMPLOYEE_ID_INPUT).get_property("value") == employee["employee_id"]


def test_ft_c02_last_name_is_required(logged_in_driver):
    wait = WebDriverWait(logged_in_driver, 15)
    open_pim(wait)
    employee = {"first_name": "Manual", "last_name": "", "employee_id": new_employee_id()}

    add_employee(wait, employee, include_last_name=False)

    error_message = wait.until(
        EC.visibility_of_element_located((
            By.XPATH,
            "//input[@name='lastName']"
            "/ancestor::div[contains(@class, 'oxd-input-group')][1]"
            "//span[contains(@class, 'oxd-input-field-error-message')]",
        )),
        message="Validation message was not visible for Last Name.",
    )
    assert error_message.text == "Required"
    assert "/pim/addEmployee" in logged_in_driver.current_url


def test_ft_c03_search_employee_by_existing_id(logged_in_driver, temporary_employee):
    wait = WebDriverWait(logged_in_driver, 15)
    employee = temporary_employee

    add_employee(wait, employee)
    wait.until(EC.url_contains("/pim/viewPersonalDetails"))
    open_pim(wait)

    search_by_employee_id(wait, employee["employee_id"])

    found_row = wait.until(
        EC.visibility_of_element_located(row_locator(employee["employee_id"])),
        message=f"Employee with Id '{employee['employee_id']}' was not found.",
    )
    cells = [cell.text for cell in found_row.find_elements(By.CSS_SELECTOR, "[role='cell']")]
    assert employee["employee_id"] in cells
    assert employee["last_name"] in cells


def test_ft_c04_search_employee_by_non_existing_id(logged_in_driver, llm_judge):
    wait = WebDriverWait(logged_in_driver, 15)
    open_pim(wait)

    search_by_employee_id(wait, new_employee_id())

    assert "No Records Found" in logged_in_driver.find_element(*RECORDS_COUNTER).text
    assert logged_in_driver.find_elements(*TABLE_ROWS) == []
    llm_judge(
        logged_in_driver,
        """
        1. Nad tabelą widoczny jest komunikat 'No Records Found'.
        2. Tabela wyników pod formularzem wyszukiwania jest całkowicie pusta (brak wierszy z danymi).
        3. Brak niekończącego się spinnera ładowania ani komunikatów o błędach systemu.
        """
    )

def test_ft_c05_edit_employee_last_name(logged_in_driver, temporary_employee, llm_judge):
    wait = WebDriverWait(logged_in_driver, 15)
    employee = temporary_employee
    updated_last_name = f"Updated{uuid4().hex[:8]}"
    last_name_field = (By.NAME, "lastName")

    add_employee(wait, employee)
    wait.until(EC.url_contains("/pim/viewPersonalDetails"))
    wait.until(EC.text_to_be_present_in_element_value(last_name_field, employee["last_name"]))

    last_name_input = wait.until(EC.element_to_be_clickable(last_name_field))
    clear_and_type(last_name_input, updated_last_name)
    assert last_name_input.get_property("value") == updated_last_name
    submit_and_wait_for_toast(wait, PERSONAL_DETAILS_SAVE)
    wait.until(EC.invisibility_of_element_located(FORM_LOADER))
    llm_judge(
        logged_in_driver,
        f"""
        1. Widoczny jest zielony komunikat potwierdzenia (toast 'Successfully Updated').
        2. W polu 'Last Name' oraz w nagłówku profilu pracownika widnieje nowe nazwisko '{updated_last_name}'.
        3. Stare nazwisko '{employee["last_name"]}' nie jest już widoczne na ekranie.
        """
    )
    open_pim(wait)
    search_by_employee_id(wait, employee["employee_id"])
    found_row = wait.until(
        EC.visibility_of_element_located(row_locator(employee["employee_id"])),
        message=f"Employee with Id '{employee['employee_id']}' was not found after the update.",
    )
    cells = [cell.text for cell in found_row.find_elements(By.CSS_SELECTOR, "[role='cell']")]
    assert updated_last_name in cells
    assert employee["last_name"] not in cells