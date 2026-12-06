import subprocess
import sys
from pathlib import Path

"""Run selected OrangeHRM tests. Set 1 to run a case or 0 to skip it."""
TESTS = {
    # A. Login and session
    "test_login.py": {
        "test_ft_a01_successful_login": 0,  # Valid login
        "test_ft_a02_login_with_incorrect_password": 0,  # Wrong password
        "test_login_with_required_field_empty[FT-A03-empty-username]": 0,  # Empty username
        "test_login_with_required_field_empty[FT-A04-empty-password]": 0,  # Empty password
        "test_ft_a05_logout_requires_login_to_access_dashboard": 0,  # Dashboard after logout
    },
    # B. Job titles
    "test_job_titles.py": {
        "test_ft_b01_add_job_title": 0,  # Add a job title
        "test_ft_b02_job_title_is_required": 0,  # Empty job title
        "test_ft_b03_edit_job_description": 0,  # Edit the description
        "test_ft_b04_delete_job_title": 0,  # Delete a job title
    },
    # C. Employees
    "test_employee.py": {
        "test_ft_c01_add_employee": 0,  # Add an employee
        "test_ft_c02_last_name_is_required": 0,  # Empty last name
        "test_ft_c03_search_employee_by_existing_id": 0,  # Find an existing ID
        "test_ft_c04_search_employee_by_non_existing_id": 0,  # Search for an unknown ID
        "test_ft_c05_edit_employee_last_name": 0,  # Change the last name
    },
    # D. Recruitment
    "test_vacancies.py": {
        "test_ft_d01_add_vacancy": 0,  # Add a vacancy
        "test_ft_d02_vacancy_name_is_required": 0,  # Empty vacancy name
        "test_ft_d03_filter_vacancies_by_job_title": 0,  # Filter by job title
        "test_ft_d04_rename_vacancy": 0,  # Rename a vacancy
    },
    # Non-functional tests
    "test_nonfunctional.py": {
        "test_nf_01_login_time": 1,  # Measure login time
        "test_nf_02_keyboard_login": 1,  # Log in using the keyboard
        "test_nf_03_login_viewport[360]": 1,  # Check the 360 px layout
        "test_nf_03_login_viewport[1280]": 1,  # Check the 1280 px layout
        "test_nf_04_password_masking": 1,  # Check password masking
    },
}

def main():
    selected = []
    for filename, cases in TESTS.items():
        for case, enabled in cases.items():
            if enabled not in (0, 1):
                sys.exit(f"Invalid switch for {case}: use 0 or 1.")
            if enabled:
                selected.append(f"tests/{filename}::{case}")

    if not selected:
        print("No tests selected.")
        return 0

    project_dir = Path(__file__).resolve().parent
    command = [sys.executable, "-m", "pytest", "-v", "-rP", *selected]
    return subprocess.run(command, cwd=project_dir).returncode

if __name__ == "__main__":
    sys.exit(main())