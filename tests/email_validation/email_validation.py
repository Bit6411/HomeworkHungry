import os
import json
import pandas as pd
from selenium import webdriver

# Change current working directory to path of this email_validation.py file
# Prevents path errors if running script from another directory
os.chdir(os.path.dirname(__file__))

# Create a test_output folder, if it does not exist already (no error raised if exists)
os.makedirs("test_output", exist_ok=True)

new_test_count = 1
test_folder = f"test_output/test_{new_test_count}"

# Create a folder in the test_output folder, check if test_1 folder exists inside
# If exists, check if test_2 folder exists
# Otherwise, create test_1_folder
# Repeat until a folder doesn't exist
while os.path.exists(test_folder):
    new_test_count += 1
    test_folder = f"test_output/test_{new_test_count}"

# Create the images_output folder for screenshots of login container and spreadsheet_output folder for Excel file output
os.makedirs(f"{test_folder}/images_output")
os.makedirs(f"{test_folder}/spreadsheet_output")

# Initialise Selenium with Edge using Edge WebDriver
driver = webdriver.Edge()

# Convert JSON array to Python list
# utf-8: Handle non-ASCII characters such as emojis
with open("emails.json", encoding="utf-8") as f:
    emails_json = json.load(f)

excel_output = []

# Open "http://localhost:8000/login" in browser
driver.get("http://localhost:8000/login")

# Loop through each object in the emails array
for i in range(len(emails_json)):
    email_address = emails_json[i]["email"]
    # Insert the email address into the email input field
    # Insert "placeholder" in the password field, as tests are to check email validation only
    driver.execute_script(
        f"""
        document.getElementById("email").value = `{email_address}`;
        document.getElementById("password").value = "placeholder";
        document.getElementById("login-submit-button").click();
        """
    )
    input_format = emails_json[i]["description"]
    if emails_json[i]["type"] == "valid":
        # Form should allow login submission
        expected_output = "Allows login form submission (as long as password is supplied)"
        # e.g. 1_valid_email.png --> 001_valid_email.png
        screenshot_file = f"{i+1:03}_valid_email.png"
    else:
        expected_output = """Displays "Your email is not formatted properly", red border on email field, form submission disallowed"""
        screenshot_file = f"{i+1:03}_invalid_email.png"
    
    # Get the number of errors on login submission
    # 0: Email formatted properly, allow login form submission
    # 1: Email not formatted properly
    numberOfErrorMessages = driver.execute_script("""return document.querySelector(".login-error-list").childNodes.length;""")
    if numberOfErrorMessages == 0:
        output = "Allows login form submission (as long as password is supplied)"
    else:
        output = """Displays "Your email is not formatted properly", red border on email field, form submission disallowed"""
    
    if output == expected_output:
        test_passed = "YES"
    else:
        test_passed = "NO"

    # Select login container, take a screenshot and save with the specified filename in the "images_output" folder
    driver.execute_script("""return document.getElementById("login-form").querySelector(".content-container");""").screenshot(f"{test_folder}/images_output/{screenshot_file}")
    # Create a row regarding the test for each email to be exported to the Excel file
    excel_output.append([input_format, email_address, expected_output, output, f"tests/email_validation/{test_folder}/images_output/{screenshot_file}", test_passed])

# Convert to pandas DataFrame object, preparing for exporting to Excel
df = pd.DataFrame(excel_output)
# Set each column name left to right
df.columns = ["Input Format", "Input Value", "Expected Output", "Output", "Screenshot File", "Test Passed"]
# Export test output to "spreadsheet_output/results.xlsx"
df.to_excel(f"{test_folder}/spreadsheet_output/test_{new_test_count}_results.xlsx", index=False)