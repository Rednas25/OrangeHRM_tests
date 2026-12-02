import pytest
from selenium import webdriver

@pytest.fixture
def driver():
    with webdriver.Chrome() as browser:
        browser.get("https://opensource-demo.orangehrmlive.com/")
        yield browser