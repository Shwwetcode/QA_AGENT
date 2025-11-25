import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Set up the path to the HTML file
html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "assets", "checkout.html"))
url = Path(html_path).resolve().as_uri()

# Set up the Chrome driver
driver = webdriver.Chrome()

# Navigate to the HTML file
driver.get(url)

# Find the form and submit it with empty fields
checkout_form = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "checkout-form"))
)
checkout_form.submit()

# Check if the error messages are displayed
name_error = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "name-error"))
)
email_error = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "email-error"))
)
address_error = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "address-error"))
)

# Assert that the error messages are displayed
assert name_error.is_displayed()
assert email_error.is_displayed()
assert address_error.is_displayed()

# Close the browser
driver.quit()