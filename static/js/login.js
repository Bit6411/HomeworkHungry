const loginForm = document.getElementById("login-form");
const email = document.getElementById("email");
const password = document.getElementById("password");
const loginErrorContainer = document.querySelector(".login-error-container");
const loginErrorList = document.querySelector(".login-error-list");

// Run this code when "Login" button is clicked, or if [ENTER] is pressed"
loginForm.addEventListener("submit", async function(event) {
    // Prevent default form submission, seamless as page does not refresh on form submission
    // Also so we can enforce stricter email validation
    event.preventDefault();
    
    email.style.borderStyle = "none";
    password.style.borderStyle = "none";
    loginErrorContainer.style.display = "none";
    loginErrorList.innerHTML = "";

    // Email must match:
    // ^[^\s@]+ : at least one character before @, not spaces or @
    // @[^\s@]+ : at least one character after @, not spaces or @
    // \.[^\s@]+$ : at least one character after a single/multiple dot(s), not spaces or @
    // const emailValidationRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const emailValidationRegex = /^(?=[a-z0-9@.!#$%&'*+/=?^_`{|}~-]{6,254}$)(?=[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@)[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(?:(?=[a-z0-9-]{1,63}\.)[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?=[a-z0-9-]{2,63}$)[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/i;

    // If email string satisfies regex string, and password is not blank
    if (emailValidationRegex.test(email.value) && password.value.length !== 0) {
        // Send POST request to /login with email and password to authenticate the user
        const form = event.target;
        const formData = new FormData(form);

        try {
            const response = await fetch("/login", {
                "method": "POST",
                "body": formData
            });

            const result = await response.json();

            if (response.ok) {
                window.location.href = "/home"
            } else {
                loginErrorList.innerHTML += `<li>${result.detail}</li>`;
                email.style.borderStyle = "solid";
                email.style.borderColor = "red";
                password.style.borderStyle = "solid";
                password.style.borderColor = "red";
                // Make the login error box and list visible
                loginErrorContainer.style.display = "block";
                loginErrorList.style.display = "block"; 
            }

        } catch (error) {
            console.error("Form submission failed")
        }

    } else {
        if (!(emailValidationRegex.test(email.value))) {
            loginErrorList.innerHTML += "<li>Your email is not formatted properly</li>";
            email.style.borderStyle = "solid";
            email.style.borderColor = "red";
        }
        if (password.value.length === 0) {
            loginErrorList.innerHTML += "<li>You must enter a password</li>";
            password.style.borderStyle = "solid";
            password.style.borderColor = "red";
        }
        // Make the login error box and list visible
        loginErrorContainer.style.display = "block";
        loginErrorList.style.display = "block";
    }  
});