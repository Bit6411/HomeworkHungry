document.querySelectorAll(".approve-button, .reject-button").forEach(function(button) {
    button.addEventListener("click", async function() {
        // data-* attribute referenced using .dataset (* is referenced in camelCase)
        const userId = button.dataset.userId;
        const table = document.querySelector("table");
        const heading = document.querySelector(".pending-school-admin-header");
        // find the closest parent tr element
        const userRow = button.closest("tr");
        // select both buttons corresponding to row where buttons are being clicked
        const rowButtons = userRow.querySelectorAll(".approve-button, .reject-button")
        // If button clicked on is approve button, set active to true, else set active to false
        // condition ? valueIfTrue : valueIfFalse
        const active = button.classList.contains("approve-button") ? true : false;

        // prevent button being clicked more than once
        rowButtons.forEach(function(rowButton) {
            rowButton.disabled = true;
        });

        try {
            const response = await fetch(`/users/${userId}/update-active`, {
                "method": "PATCH",
                // tell server to expect JSON
                "headers": {"Content-Type": "application/json"},
                // only send cookies if the request is same-origin (origin: protocol://domain:port)
                "credentials": "same-origin",
                // convert to JSON string
                "body": JSON.stringify({active: active})
            });

            // if approve button pressed, change user row to green. otherwise, red
            userRow.style.backgroundColor = button.classList.contains("approve-button") ? "#28a745" : "#dc3545";

            // after 1.5 seconds (1500 ms), delete the table row
            // setTimeout is asynchronous, meaning later lines execute before the 1.5 second delay
            setTimeout(function() {
                userRow.remove();
                // get number of table rows
                const userRowsLength = document.querySelector("tbody").querySelectorAll("tr").length;
                // if no more users in the table
                if (userRowsLength === 0) {
                    table.remove();
                    heading.innerHTML = "No pending school administrator accounts";
                    // change class name so header has red colour
                    heading.className = "no-pending-school-admin-header";
                }  
            }, 1500);

        } catch (error) {
            console.error("HTTP request failed");
            console.error(error);
            // enable buttons so they can be pressed again
            rowButtons.forEach(function(rowButton) {
                rowButton.disabled = false;
            });
        }
    });
});