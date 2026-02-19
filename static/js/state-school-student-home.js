const tabs = document.querySelectorAll(".tab");
const homeworksContainer = document.querySelector(".homeworks");

async function loadHomeworks(dueState) {
    let homeworkRows = "";

    try {
        // URL needs origin before endpoint
        const url = new URL("/homeworks", window.location.origin);
        url.searchParams.set("due_state", dueState);

        // Send GET request to retrieve homeworks JSON
        const response = await fetch(url);
        const homeworks = await response.json();

        console.log(homeworks)

        homeworks.forEach(homework => {
            let daysDifferenceText;
            let dueStateMarkerColor;

            // Check if the days_remaining is days "ago" or days "remaining"
            if (homework.days_remaining < 0) {
                daysDifferenceText = "ago";

                // Change due state marker colour to green if submitted, otherwise red
                if (homework.submitted === true) {
                    dueStateMarkerColor = "green";
                } else {
                    dueStateMarkerColor = "orange";
                }

            } else {
                daysDifferenceText = "remaining";

                // Change due state marker colour to green if submitted, otherwise red
                if (homework.submitted === true) {
                    dueStateMarkerColor = "green";
                } else {
                    dueStateMarkerColor = "red";
                }
            }

            // Take the absolute (positive) value of the number of days returned
            const absoluteDaysDifference = Math.abs(homework.days_remaining);

            const setDate = homework.set_date;
            const dueDate = homework.due_date;

            // Each section of date separated by dash stored
            const [setDateYear, setDateMonth, setDateDay] = setDate.split("-");
            const [dueDateYear, dueDateMonth, dueDateDay] = dueDate.split("-");

            // Rewrite "YYYY-MM-DD" into "DD/MM/YYYY"
            const formattedSetDate = `${setDateDay}/${setDateMonth}/${setDateYear}`
            const formattedDueDate = `${dueDateDay}/${dueDateMonth}/${dueDateYear}`

            homeworkRows = homeworkRows +
            `
            <div class="homework">
                <div class="due-state-marker" style="background-color: ${dueStateMarkerColor};"></div>
                <div class="days-remaining-container">
                    <span class="days-remaining-number">${absoluteDaysDifference}</span>
                    <span>days</span>
                    <span>${daysDifferenceText}</span>
                    </div>
                <div class="homework-info">
                    <a href="/homeworks/${homework.homework_id}/view"><span class="homework-title">${homework.title}</span></a>
                    <span class="homework-class-details truncate">${homework.class_summary.class_name} (${homework.class_summary.class_code})</span>
                    <span class="homework-set">Set: ${formattedSetDate}</span>
                    <span class="homework-due">Due: ${formattedDueDate}</span>
                </div>
            </div>
            `
        });
    
        homeworksContainer.innerHTML = homeworkRows;
    
    } catch (error) {
        console.error(error)
    }
}

tabs.forEach(function(tab) {
    tab.addEventListener("click", function() {
        // If overdue tab selected, display helpful alert and take no action
        if (tab.id === "overdue-tab") {
            alert("Sorry! This feature is not available yet.");
            return;
        }
        
        // Remove "active" class from all tabs apart from whichever is clicked
        for (let i = 0; i < tabs.length; i++) {
            if (tabs[i] !== tab) {
                tabs[i].classList.remove("active");
            }
        }

        if (tab.id === "upcoming-tab") {
            loadHomeworks("upcoming");
        } else if (tab.id === "past-tab") {
            loadHomeworks("past");
        }

        // Add "active" class to whichever tab is clicked, except overdue since not developed yet
        tab.classList.add("active");
    });
});

// Trigger clicking the "Upcoming" tab on page load
tabs[0].click();