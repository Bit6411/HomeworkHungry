const passwords = [
  // Valid passwords (but form still invalid due to email)
  {
    description: "Has uppercase, lowercase, number, and special character",
    value: "Aq7!mZ$2",
    valid: true,
    expectedErrors: [
      "Email is not formatted properly"
    ]
  },
  {
    description: "Has uppercase, lowercase, number, and special character",
    value: "9#rT@kLw",
    valid: true,
    expectedErrors: [
      "Email is not formatted properly"
    ]
  },
  {
    description: "Has uppercase, lowercase, number, and special character",
    value: "M4!xP&cQ",
    valid: true,
    expectedErrors: [
      "Email is not formatted properly"
    ]
  },
  {
    description: "Has uppercase, lowercase, number, and special character",
    value: "zR8$A!nK",
    valid: true,
    expectedErrors: [
      "Email is not formatted properly"
    ]
  },

  // Invalid passwords
  {
    description: "Missing special character",
    value: "Abc123XY",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password must include a special character"
    ]
  },
  {
    description: "Missing uppercase letter",
    value: "abc7!xyz",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password must include an uppercase letter"
    ]
  },
  {
    description: "Missing lowercase letter",
    value: "ABC9@XYZ",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password must include a lowercase letter"
    ]
  },
  {
    description: "Missing number",
    value: "Abc!XYZ$",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password must have at least one number"
    ]
  },
  {
    description: "Only lowercase letters and numbers",
    value: "abc12345",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password must include an uppercase letter",
      "Password must include a special character"
    ]
  },
  {
    description: "Only letters",
    value: "AbCdEfGh",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password must have at least one number",
      "Password must include a special character"
    ]
  },
  {
    description: "Contains spaces",
    value: "Abc 123!X",
    valid: false,
    expectedErrors: [
      "Email is not formatted properly",
      "Password cannot contain spaces"
    ]
  }
];

document.getElementById("firstName").value = "John";
document.getElementById("lastName").value = "Doe";

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

// Check if two arrays are the same
function arraysEqual(a, b) {
  // Check if length of arrays are equal
  // AND check if every value for each index in one array matches that of the second array
  return a.length === b.length && a.every((val, index) => val === b[index]);
}

async function testPasswords() {
  let testCounter = 1;

  for (const password of passwords) {
    const currentPassword = password.value;
    const currentPasswordDescription = password.description;
    const expectedErrors = password.expectedErrors;
    let actualErrors = [];

    // reset the error list first
    const errorList = document.getElementById("modal-create-account").querySelector("ul.error-list");
    errorList.innerHTML = "";

    // set the password
    document.getElementById("password").value = currentPassword;

    // click the button inside the modal
    document.getElementById("modal-create-account").querySelector(".create-resource-button").click();

    // wait for the errors to appear (max 5s)
    let liElems = [];

    // get UNIX timestamp in ms
    const startTime = Date.now();
    
    while ((liElems = errorList.querySelectorAll('li')).length === 0) {
      await sleep(100);
      if (Date.now() - startTime > 5000) {
        console.warn(`Timeout waiting for errors for password: ${currentPassword}`);
        break;
      }
    }

    // collect actual errors
    liElems.forEach(li => actualErrors.push(li.innerHTML));

    console.warn(`TEST ${testCounter}: ${currentPasswordDescription}`);
    console.log(`Password: ${currentPassword}`);
    console.log(`Actual errors: ${actualErrors}`);
    console.log(`Expected errors: ${expectedErrors}`);

    // If actual errors match expected errors, test was successful
    const testSuccessful = arraysEqual(actualErrors, expectedErrors)
  
    if (testSuccessful) {
      console.log(`Test passed: ${String(testSuccessful).toUpperCase()}`);
    } else {
      console.error(`Test passed: ${String(testSuccessful).toUpperCase()}`);
    }

    testCounter++;
  }
}

// run the async test
testPasswords();
