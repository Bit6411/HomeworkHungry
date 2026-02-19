const tabs = document.querySelectorAll(".tab");
const searchInput = document.getElementById("search-input");
const searchCharCount = document.getElementById("search-char-count");
const table = document.querySelector("table");
const tableHeader = document.getElementById("classes-table-header");
const tableBody = document.getElementById("classes-table-body");
const pageSizeDropdown = document.getElementById("page-size");
const pageInfo = document.getElementById("page-info");
const pageNumbersContainer = document.getElementById("page-numbers");
const pagePrevButton = document.getElementById("page-prev");
const pageNextButton = document.getElementById("page-next");
const dialogs = document.querySelectorAll("dialog");
const modalForms = document.querySelectorAll("form");
const modalInputElems = document.querySelectorAll(".modal-create-input");
const modalCharCountParagraphs = document.querySelectorAll(".modal-char-count");
const modalSubmitButtons = document.querySelectorAll(".modal-form[data-action]");

// Load classes (page 1) from search query when no typing for 500ms (0.5 seconds)
const debouncedClassSearch = debounce(function() {
    loadClasses(1);
}, 500);

// Load accounts (page 1) from search query when no typing for 500ms (0.5 seconds)
const debouncedAccountSearch = debounce(function() {
    loadAccounts(1);
}, 500);

// Generic debounce function where any function can be passed in
function debounce(func, delay) {
    let timeoutId;
    
    // return a debounced function that clears the timeout and sets it again on subsequent calls
    return function (...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func.apply(this, args), delay);
    };
};

function closeAllModals() {
    dialogs.forEach(dialog => {
        // When modal is displayed, "open" attribute is true
        if (dialog.open) {
            // Close each individual modal
            dialog.close();
        }
    });
}

function openModal(id) {
    // Prevent modals from stacking
    closeAllModals();
    // Select modal by its id
    const dialog = document.getElementById(id);
    // If dialog found, make the modal visible
    if (dialog) {
        dialog.showModal();
    }
}

// Handle clicks for modals using event delegation
document.addEventListener("click", function(event) {
    const openButton = event.target.closest("[data-modal]");
    const closeButton = event.target.closest("[data-close]");

    // If "Create <resource>" button clicked, open its corresponding modal
    if (openButton) {
        openModal(openButton.dataset.modal);
        // Prevent further execution
        return; 
    }

    // If "Close" button on modal clicked, hide the modal
    if (closeButton) {
        closeAllModals();
    }
});

modalInputElems.forEach(modalInputElem => {
    modalInputElem.addEventListener("input", function() {
        // Get character count element associated with whichever resource is trying to be created
        const modalCharCountParagraph = modalInputElem.closest(".modal-input-row").querySelector(".modal-char-count");
        const modalInputCharCount = modalInputElem.value.length;
        const maxCharCountLength = modalCharCountParagraph.dataset.maxCharCount;

        // Update character count paragraph
        modalCharCountParagraph.innerHTML = `(${modalInputCharCount}/${maxCharCountLength} characters)`;

        if (modalInputCharCount >= maxCharCountLength) {
            modalCharCountParagraph.style.color = "red";
        } else {
            modalCharCountParagraph.style.color = "";
        }
    });
});

modalForms.forEach(modalForm => {
    modalForm.addEventListener("submit", async function(event) {
        const errorMessageContainer = modalForm.querySelector(".error-container");
        const errorMessageList = errorMessageContainer.querySelector(".error-list");

        let path;
        let payload;
        let errorMessages = [];

        // Consider inputs for creating class
        let className;
        let classCode;

        // Consider inputs for creating account
        let email;
        let password;
        let firstName;
        let lastName;
        let roleName;
        
        // Prevent default form submission
        event.preventDefault();

        // Reset error message list
        errorMessageList.innerHTML = "";

        const form = event.target;
        const formData = new FormData(form);

        if (modalForm.dataset.action === "create-class") {
            path = "/classes";
            
            className = formData.get("class_name").trim();
            classCode = formData.get("class_code").trim();

            payload = {
                class_name: className,
                class_code: classCode
            }

            // Validation for form data
            if (className.length === 0) {
                // Add empty class name error message to array of error messages
                errorMessages.push("Class name cannot be empty");
            }    
            if (classCode.length === 0)  {
                // Add empty class code error message to array of error messages
                errorMessages.push("Class code cannot be empty");
            }

        } else if (modalForm.dataset.action === "create-account") {
            path = "/accounts";

            email = formData.get("email").trim();
            password = formData.get("password");
            firstName = formData.get("first_name").trim();
            lastName = formData.get("last_name").trim();
            roleName = formData.get("role_name");

            payload = {
                email: email,
                password: password,
                first_name: firstName,
                last_name: lastName,
                role_name: roleName
            }

            // Validation for form data

            const emailValidationRegex = /^(?=[a-z0-9@.!#$%&'*+/=?^_`{|}~-]{6,254}$)(?=[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@)[a-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[a-z0-9!#$%&'*+/=?^_`{|}~-]+)*@(?:(?=[a-z0-9-]{1,63}\.)[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+(?=[a-z0-9-]{2,63}$)[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/i;
            const emailFormattedCorrectly = emailValidationRegex.test(email);

            if (!emailFormattedCorrectly) {
                errorMessages.push("Email is not formatted properly");
            }
            
            if (firstName.length === 0) {
                errorMessages.push("First name cannot be empty");
            }
            
            if (lastName.length === 0) {
                errorMessages.push("Last name cannot be empty");    
            }

            let hasWhitespace = false;
            let hasLowerChar = false;
            let hasUpperChar = false;
            let hasNumber = false;
            let hasSpecialChar = false;
            
            // Iterate through each character of the password
            for (const char of password) {
                // Check if characters have specific pattern using regex
                const charHasWhitespace = /\s/.test(char);
                const charHasNumber = /\d/.test(char);
                const charHasSpecial = /[!"#$%&'()*+,\-./:;<=>?@[\\\]^_`{|}~]/.test(char);


                if (charHasWhitespace) {
                    hasWhitespace = true;
                }

                // Check if character is lowercase (between lowercase "a" to lowercase "z")
                if (char >= "a" && char <= "z") {
                    hasLowerChar = true;
                }

                // Check if character is lowercase (between lowercase "A" to lowercase "Z")
                if (char >= "A" && char <= "Z") {
                    hasUpperChar = true;
                }

                if (charHasNumber) {
                    hasNumber = true;
                }

                if (charHasSpecial) {
                    hasSpecialChar = true;
                }
            }

            if (hasWhitespace) {
                errorMessages.push("Password cannot contain spaces")
            }

            if (!hasLowerChar) {
                errorMessages.push("Password must include a lowercase letter")
            }

            if (!hasUpperChar) {
                errorMessages.push("Password must include an uppercase letter")
            }

            if (!hasNumber) {
                errorMessages.push("Password must have at least one number")
            }
            
            if (!hasSpecialChar) {
                errorMessages.push("Password must include a special character")
            }
        }
        
        errorMessages.forEach(errorMessage => {
            errorMessageList.innerHTML += `<li>${errorMessage}</li>`;
            console.error(errorMessage);
        });

        if (errorMessages.length === 0) {
            try {
                const response = await fetch(`${path}`, {
                    "method": "POST",
                    "headers": {"Content-Type": "application/json"},
                    "body": JSON.stringify(payload)
                });
                const result = await response.json();

                // In future, a toast or suitable HTML should be displayed when class created successfully
                if (response.ok) {
                    // Close modal form for user experience if successful
                    closeAllModals();
                    
                    // Reset character count for all inputs for forms
                    modalForm.querySelectorAll(".modal-input-row").forEach(input => {
                        const modalCharCountParagraph = input.querySelector(".modal-char-count");

                        if (modalCharCountParagraph) {
                            const maxCharCountLength = modalCharCountParagraph.dataset.maxCharCount;
                            modalCharCountParagraph.innerHTML = `(0/${maxCharCountLength} characters)`;
                        }
                    });

                    // Reset input values so they are empty
                    modalForm.reset();
                    
                    if (modalForm.dataset.action === "create-class") {
                        // Potentially show newly created class on table
                        loadClasses(1);
                        // Alert comes before DOM updates regardless of which line is placed before
                        alert("The class was created successfully");
                    } else if (modalForm.dataset.action === "create-account") {
                        // Potentially show newly created account on table
                        loadAccounts(1);
                        // Alert comes before DOM updates regardless of which line is placed before
                        alert("The account was created successfully");
                    } else {
                        console.error(`Unknown modal form action: ${modalForm.dataset.action}`)
                    }
                    
                } else {
                    // Alert comes before DOM updates regardless of which line is placed before
                    errorMessageList.innerHTML = `<li>${result.detail}</li>`;
                    
                    if (modalForm.dataset.action === "create-class") {
                        alert("The class was unable to be created. Click OK to show details");
                    } else if (modalForm.dataset.action === "create-account") {
                        alert("The account was unable to be created. Click OK to show details");
                    } else {
                        console.error(`Unknown modal form action: ${modalForm.dataset.action}`)                
                    }
                }
            } catch (error) {
                console.error(error)
            }   
        }
    });
});

// Reusable function to load classes in table
async function loadClasses(pageNumber) {
    // Initially, and on each search, keep previous and next page buttons disabled
    pagePrevButton.disabled = false;
    pageNextButton.disabled = false;

    // get query from search box, and remove whitespace on either end of the string
    const query = document.getElementById("search-input").value.trim();
    const limit = document.getElementById("page-size").value;
    // offset = (rows per page) * (page number - 1) 
    const offset = limit * (pageNumber - 1);

    try {
        // URL needs origin before endpoint
        const url = new URL("/school-admin/classes", window.location.origin);
        url.searchParams.set("q", `${query}`);
        url.searchParams.set("limit", `${limit}`);
        url.searchParams.set("offset", `${offset}`);
        
        // Send GET request to retrieve classes JSON
        const response = await fetch(url);
        const data = await response.json();

        // Update the table if there is at least one result for that page
        if (data.page_total_results_count !== 0) {
            let classRows = "";
            for (let i = 0; i < data.classes.length; i++) {
                classRows = classRows + 
                `
                <tr>
                    <td>${data.classes[i].class_name}</td>
                    <td>${data.classes[i].class_code}</td>
                    <td>${data.classes[i].teacher_count}</td>
                    <td>${data.classes[i].student_count}</td>
                    <td><button class="manage-button">Manage</button></td>
                <tr>
                `
            }
            tableHeader.innerHTML = `
                <tr>
                    <th>Class Name</th>
                    <th>Class Code</th>
                    <th>Teachers</th>
                    <th>Students</th>
                    <th>Actions</th>
                </tr>
            `
            tableBody.innerHTML = classRows;

            // Display max number of results per page unless there are less results left, then display the number of results
            const resultsShown = ((limit + offset) > data.page_total_results_count) ? data.page_total_results_count : limit;
            const currentPageFirstResultShown = offset + 1;
            const currentPageLastResultShown = ((limit + offset) > data.page_total_results_count) ? (data.page_total_results_count + offset) : data.total_results_count;
            // Divide total results by number of results per page, round up always
            const numberOfPages = Math.ceil(data.total_results_count / limit);

            pageInfo.innerHTML = `Showing ${resultsShown} of ${data.total_results_count} results (${currentPageFirstResultShown} to ${currentPageLastResultShown})`;

            let newPageNumbers = "";
            for (let newPageNumber = 1; newPageNumber < numberOfPages + 1; newPageNumber++) {
                newPageNumbers = newPageNumbers +
                `
                <button type="button" class="page-button" id="page-${newPageNumber}" data-page-number="${newPageNumber}" aria-label="Page ${newPageNumber}">${newPageNumber}</button>
                `
            }

            pageNumbersContainer.innerHTML = newPageNumbers;
            const currentPage = document.getElementById(`page-${pageNumber}`);
            const currentPageNumber = Number(currentPage.dataset.pageNumber);

            // Disable previous page button if on page 1
            if (currentPageNumber === 1) {
                pagePrevButton.disabled = true;
            }

            // Disable next page button if on last page
            if (currentPageNumber === numberOfPages) {
                pageNextButton.disabled = true;
            }

            currentPage.disabled = true;
            currentPage.classList.add("active");

            const pageButtons = document.querySelectorAll(".page-button");

            // elem.style.display = ""; => default display type
            table.style.display = "";
            pageButtons.forEach(function(pageButton) {
                pageButton.style.display = "";
            });

        } else {
            const pageButtons = document.querySelectorAll(".page-button");

            // Hide table instead of deleting
            table.style.display = "none";
            // Hide all page buttons
            pageButtons.forEach(function(pageButton) {
                pageButton.style.display = "none";
            });
            // Update page info text
            pageInfo.innerHTML = "No results found";
        }

    } catch (error) {
        console.error("HTTP request failed")
        console.error(error)
    }
}

// Reusable function to load accounts in table
async function loadAccounts(pageNumber) {
    // Initially, and on each search, keep previous and next page buttons disabled
    pagePrevButton.disabled = false;
    pageNextButton.disabled = false;

    // get query from search box, and remove whitespace on either end of the string
    const query = document.getElementById("search-input").value.trim();
    const limit = document.getElementById("page-size").value;
    // offset = (rows per page) * (page number - 1) 
    const offset = limit * (pageNumber - 1);

    try {
        // URL needs origin before endpoint
        const url = new URL("/school-admin/accounts", window.location.origin);
        url.searchParams.set("q", `${query}`);
        url.searchParams.set("limit", `${limit}`);
        url.searchParams.set("offset", `${offset}`);
        
        // Send GET request to retrieve classes JSON
        const response = await fetch(url);
        const data = await response.json();

        // Update the table if there is at least one result for that page
        if (data.page_total_results_count !== 0) {
            let accountRows = "";
            for (let i = 0; i < data.accounts.length; i++) {
                let classRow = "";
                
                if (data.accounts[i].classes.length !== 0) {
                    for (let x = 0; x < data.accounts[i].classes.length; x++) {
                        const className = data.accounts[i].classes[x].class_name;
                        const classCode = data.accounts[i].classes[x].class_code;
                        // Show class code in Classes section, hovering over shows class name
                        classRow = classRow + 
                        `
                        <div title="${className}">${classCode}</div>
                        `
                    }
                // Clearly indicate user has no classes
                } else {
                    classRow = "<div>None</div>"
                }

                accountRows = accountRows + 
                `
                <tr>
                    <td>${data.accounts[i].first_name} ${data.accounts[i].last_name}</td>
                    <td>${data.accounts[i].email}</td>
                    <td>${data.accounts[i].role}</td>
                    <td>${classRow}</td>
                    <td>${data.accounts[i].active ? "Active" : "Inactive"}</td>
                    <td><button class="manage-button">Manage</button></td>
                <tr>
                `
            }
            tableHeader.innerHTML = `
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Classes</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            `
            tableBody.innerHTML = accountRows;

            // Display max number of results per page unless there are less results left, then display the number of results
            const resultsShown = ((limit + offset) > data.page_total_results_count) ? data.page_total_results_count : limit;
            const currentPageFirstResultShown = offset + 1;
            const currentPageLastResultShown = ((limit + offset) > data.page_total_results_count) ? (data.page_total_results_count + offset) : data.total_results_count;
            // Divide total results by number of results per page, round up always
            const numberOfPages = Math.ceil(data.total_results_count / limit);

            pageInfo.innerHTML = `Showing ${resultsShown} of ${data.total_results_count} results (${currentPageFirstResultShown} to ${currentPageLastResultShown})`;

            let newPageNumbers = "";
            for (let newPageNumber = 1; newPageNumber < numberOfPages + 1; newPageNumber++) {
                newPageNumbers = newPageNumbers +
                `
                <button type="button" class="page-button" id="page-${newPageNumber}" data-page-number="${newPageNumber}" aria-label="Page ${newPageNumber}">${newPageNumber}</button>
                `
            }

            pageNumbersContainer.innerHTML = newPageNumbers;
            const currentPage = document.getElementById(`page-${pageNumber}`);
            const currentPageNumber = Number(currentPage.dataset.pageNumber);

            // Disable previous page button if on page 1
            if (currentPageNumber === 1) {
                pagePrevButton.disabled = true;
            }

            // Disable next page button if on last page
            if (currentPageNumber === numberOfPages) {
                pageNextButton.disabled = true;
            }

            currentPage.disabled = true;
            currentPage.classList.add("active");

            const pageButtons = document.querySelectorAll(".page-button");

            // elem.style.display = ""; => default display type
            table.style.display = "";
            pageButtons.forEach(function(pageButton) {
                pageButton.style.display = "";
            });

        } else {
            const pageButtons = document.querySelectorAll(".page-button");

            // Hide table instead of deleting
            table.style.display = "none";
            // Hide all page buttons
            pageButtons.forEach(function(pageButton) {
                pageButton.style.display = "none";
            });
            // Update page info text
            pageInfo.innerHTML = "No results found";
        }

    } catch (error) {
        console.error("HTTP request failed")
        console.error(error)
    }
}

tabs.forEach(function(tab) {
    tab.addEventListener("click", function() {
        let maxCharCountLength;
        
        // Reset search query to blank when tab is clicked
        searchInput.value = "";

        // If max character count exceeded from another tab, reset character count to default colour
        searchCharCount.style.color = "";

        // Remove "active" class from all tabs apart from whichever is clicked
        for (let i = 0; i < tabs.length; i++) {
            if (tabs[i] !== tab) {
                tabs[i].classList.remove("active");
            }
        }

        if (tab.id === "classes-tab") {
            const pageNumber = 1;
            maxCharCountLength = 100
            searchInput.maxLength = maxCharCountLength; 
            loadClasses(pageNumber);
        } else if (tab.id === "accounts-tab") {
            const pageNumber = 1;
            maxCharCountLength = 254;
            searchInput.maxLength = maxCharCountLength;
            loadAccounts(pageNumber);
        }

        searchCharCount.innerHTML = `${searchInput.value.length}/${maxCharCountLength} characters`;

        // Add "active" class to whichever tab is clicked
        tab.classList.add("active");
    });
});

// Trigger when input on search box changes
searchInput.addEventListener("input", function() {
    const searchCharCountLength = searchInput.value.length;
    const activeTab = document.querySelector(".tab.active");

    // Declare maxCharCountLength in outer scope (variable in {} only accessibly within that {})
    let maxCharCountLength;

    if (activeTab.id === "classes-tab") {
        maxCharCountLength = 100;
    } else if (activeTab.id === "accounts-tab") {
        maxCharCountLength = 254;
    }

    // Display number of characters on search box out of 100
    searchCharCount.innerHTML = `${searchInput.value.length}/${maxCharCountLength} characters`;

    // If search box has 100 characters (or more due to JS)
    if (searchCharCountLength >= maxCharCountLength) {
        searchCharCount.style.color = "red";
    
    // otherwise, remove character count red text colour
    } else {
        searchCharCount.style.color = "";
    }

    // If on "Classes" tab and search query character length is less than or equal to 100 characters
    if (activeTab.id === "classes-tab" && searchCharCountLength <= maxCharCountLength) {
        // Call debounced class search function
        debouncedClassSearch();
    // If on "Accounts" tab and search query character length is less than or equal to 254 characters
    } else if (activeTab.id === "accounts-tab" && searchCharCountLength <= maxCharCountLength) {
        // Call debounced account search function
        debouncedAccountSearch();
    }
});

// Trigger when page size is changed
pageSizeDropdown.addEventListener("change", function() {
    const activeTab = document.querySelector(".tab.active");
    const pageNumber = 1;
    
    if (activeTab.id === "classes-tab") {
        loadClasses(pageNumber);
    } else if (activeTab.id === "accounts-tab") {
        loadAccounts(pageNumber);
    }
});

// Trigger when any element in the pageNumbers container is clicked (excluding < and >)
pageNumbersContainer.addEventListener("click", function(event) {
    // .closest() takes a query selector, includes element itself and ancestors
    // cannot use .querySelector() as only searches descendants, excluding element itself
    // Select the page number button clicked
    const pageNumberButtonClicked = event.target.closest(".page-button");

    // Do not load resources if the <div> was clicked instead of a page button
    if (!pageNumberButtonClicked) return;

    const activeTab = document.querySelector(".tab.active");
    const pageNumberClicked = Number(pageNumberButtonClicked.dataset.pageNumber);

    if (activeTab.id === "classes-tab") {
        loadClasses(pageNumberClicked);
    } else if (activeTab.id === "accounts-tab") {
        loadAccounts(pageNumberClicked);
    }
});

pagePrevButton.addEventListener("click", function() {
    const activeTab = document.querySelector(".tab.active");
    const currentPageNumber = Number(document.querySelector(".page-button.active").dataset.pageNumber);
    
    if (activeTab.id === "classes-tab") {
        loadClasses(currentPageNumber - 1);
    } else if (activeTab.id === "accounts-tab") {
        loadAccounts(currentPageNumber - 1);
    }
});

pageNextButton.addEventListener("click", function() {
    const activeTab = document.querySelector(".tab.active");
    const currentPageNumber = Number(document.querySelector(".page-button.active").dataset.pageNumber);

    if (activeTab.id === "classes-tab") {
        loadClasses(currentPageNumber + 1);
    } else if (activeTab.id === "accounts-tab") {
        loadAccounts(currentPageNumber + 1);
    }
});

// Trigger clicking the "Classes" tab on page load
tabs[0].click();