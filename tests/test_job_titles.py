from uuid import uuid4
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import pytest
import sys
from selenium.webdriver.common.keys import Keys
SELECT_ALL = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL
def open_job_titles(wait):
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Admin"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//nav//span[contains(., 'Job')]"))).click()
    wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Job Titles"))).click()

def delete_job_title(wait, job_title):
    row_xpath = f"//*[@role='row'][.//*[@role='cell' and .='{job_title}']]"
    delete_button = (By.XPATH,f"{row_xpath}//button[.//i[contains(@class, 'bi-trash')]]",)
    confirm_button = (By.XPATH, "//button[contains(., 'Yes, Delete')]")

    wait.until(EC.element_to_be_clickable(delete_button)).click()
    wait.until(EC.element_to_be_clickable(confirm_button)).click()
    wait.until(EC.invisibility_of_element_located((By.XPATH, row_xpath)))
def clear_and_type(element, text: str):
    current = element.get_property("value") or ""
    if current:
        element.send_keys(Keys.END)
        element.send_keys(Keys.BACKSPACE * len(current))
    element.send_keys(text)

@pytest.fixture
# create unique name and clean up a job title if test leaves it behind
def temporary_job_title(logged_in_driver):
    wait = WebDriverWait(logged_in_driver, 15)
    open_job_titles(wait)
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]")))

    list_url = logged_in_driver.current_url
    job_title = f"Manual_Tester {uuid4().hex}"

    yield job_title

    # Return to the list
    logged_in_driver.get(list_url)
    wait.until(EC.visibility_of_element_located((By.XPATH,"//span[contains(., 'Records Found') or contains(., 'Record Found')]",)))

    # Delete the record if test created it.
    row = (By.XPATH, f"//*[@role='row'][.//*[@role='cell' and .='{job_title}']]")
    if logged_in_driver.find_elements(*row):
        delete_job_title(wait, job_title)

def test_ft_b01_add_job_title(logged_in_driver, temporary_job_title, llm_judge):
    wait = WebDriverWait(logged_in_driver, 15)
    job_title = temporary_job_title
    description = "Manual_Tester description"

    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//label[.='Job Title']/following::input[1]"))).send_keys(job_title)
    wait.until(EC.element_to_be_clickable((By.XPATH, "//label[.='Job Description']/following::textarea[1]"))).send_keys(description)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))).click()

    # Verify the description in the row with the saved title.
    saved_row = wait.until(
        EC.visibility_of_element_located((
            By.XPATH,
            f"//*[@role='row'][.//*[@role='cell' and .='{job_title}']]",
        )),
        message=f"Job title '{job_title}' was not found after saving.",
    )
    assert description in [cell.text for cell in saved_row.find_elements(By.CSS_SELECTOR, "[role='cell']")]
    logged_in_driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", saved_row)
    llm_judge(
        logged_in_driver,
        f"""
        1. Na liście stanowisk (Job Titles) widoczny jest wiersz o nazwie '{job_title}'.
        2. W kolumnie opisu obok tego stanowiska widoczny jest tekst '{description}'.
        3. Układ tabeli jest czytelny: kolumny są wyrównane, a ikony edycji (ołówek) i usuwania (kosz) są widoczne po prawej stronie wiersza.
        """
    )
def test_ft_b02_job_title_is_required(logged_in_driver):
    wait = WebDriverWait(logged_in_driver, 15)
    open_job_titles(wait)

    # Submit the form with the job title empty
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]"))).click()
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))).click()

    error_message = wait.until(
        EC.visibility_of_element_located((
            By.XPATH,
            "//div[contains(concat(' ', @class, ' '), ' oxd-input-group ')]"
            "[.//label[.='Job Title']]"
            "//span[contains(@class, 'oxd-input-field-error-message')]",
        )),
        message="Validation message was not visible for Job Title.",
    )
    assert error_message.text == "Required"

def test_ft_b03_edit_job_description(logged_in_driver, temporary_job_title):
    wait = WebDriverWait(logged_in_driver, 15)
    job_title = temporary_job_title
    original_description = "Initial job description"
    updated_description = "Updated job description"

    description_field = (By.XPATH,"//label[.='Job Description']/following::textarea[1]",)
    save_button = (By.CSS_SELECTOR, "button[type='submit']")
    edit_button = (By.XPATH, f"//*[@role='row'][.//*[@role='cell' and .='{job_title}']]" "//button[.//i[contains(@class, 'bi-pencil-fill')]]",)

    # Create a job title for test case.
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//label[.='Job Title']/following::input[1]"))).send_keys(job_title)
    wait.until(EC.element_to_be_clickable(description_field)).send_keys(original_description)
    wait.until(EC.element_to_be_clickable(save_button)).click()

    # Open the saved title -> update its description.
    wait.until(EC.element_to_be_clickable(edit_button)).click()
    wait.until(EC.text_to_be_present_in_element_value(description_field, original_description))
    description_input = wait.until(EC.element_to_be_clickable(description_field))

    # Clear Previous descrption
    clear_and_type(description_input, updated_description)
    assert description_input.get_property("value") == updated_description
    wait.until(EC.element_to_be_clickable(save_button)).click()

    # Reopen the job title and verify the saved description.
    wait.until(EC.element_to_be_clickable(edit_button)).click()
    wait.until(EC.text_to_be_present_in_element_value(description_field, updated_description))
    assert logged_in_driver.find_element(*description_field).get_property("value") == updated_description

def test_ft_b04_delete_job_title(logged_in_driver, temporary_job_title):
    wait = WebDriverWait(logged_in_driver, 15)
    job_title = temporary_job_title
    row = (By.XPATH, f"//*[@role='row'][.//*[@role='cell' and .='{job_title}']]")

    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Add')]"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//label[.='Job Title']/following::input[1]"))).send_keys(job_title)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']"))).click()
    wait.until(EC.visibility_of_element_located(row))

    # Delete the job title and verify it.
    delete_job_title(wait, job_title)
    logged_in_driver.refresh()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//span[contains(., 'Records Found') or contains(., 'Record Found')]")))
    assert not logged_in_driver.find_elements(*row), f"Deleted job title still exists: {job_title}"


