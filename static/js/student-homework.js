const titleElem = document.getElementById("title");
const classDetailsElem = document.getElementById("class-details");
const teacherDetailsElem = document.getElementById("teacher-details");
const setDateElem = document.getElementById("set-date");
const dueDateElem = document.getElementById("due-date");
const descriptionElem = document.getElementById("description");
const fileUploadContainer = document.querySelector(".file-uploads-container");
const openSubmitModalButton = document.getElementById("open-submit-modal");
const submitHomeworkModal = document.getElementById("modal-submit-homework");
const closeSubmitModalButton = document.querySelector("[data-close]");
const textSubmissionTextarea = document.getElementById("text-submission"); 
const textSubmissionCharCountParagraph = document.getElementById("text-submission-char-count");
const fileUploadSubmissionInput = document.getElementById("file-upload-submission-input");
const filesUploadedSubmissionList = document.getElementById("files-uploaded-submission-list");
const submitHomeworkButton = document.getElementById("submit-homework-button");

async function loadHomework() {
    try {
        // URL needs origin before endpoint, slice off "/view" from current URL.
        const url = String(new URL(window.location.pathname, window.location.origin)).slice(0, -5);

        // Send GET request to retrieve homeworks JSON.
        const response = await fetch(url);
        const homework = await response.json();

        const title = homework.title;

        const className = homework.class_summary.class_name;
        const classCode = homework.class_summary.class_code;
        const classHomeworkString = `${className} (${classCode})`;

        const createdByFirstName = homework.created_by.first_name;
        const createdByLastName = homework.created_by.last_name;
        const createdByString = `Set by ${createdByFirstName} ${createdByLastName}`;

        const setDate = homework.set_date;
        const dueDate = homework.due_date;

        // Each section of date separated by dash stored.
        const [setDateYear, setDateMonth, setDateDay] = setDate.split("-");
        const [dueDateYear, dueDateMonth, dueDateDay] = dueDate.split("-");
        
        // Rewrite "YYYY-MM-DD" into "DD/MM/YYYY".
        const formattedSetDate = `${setDateDay}/${setDateMonth}/${setDateYear}`;
        const formattedDueDate = `${dueDateDay}/${dueDateMonth}/${dueDateYear}`;

        const setDateString = `Set on ${formattedSetDate}`;
        const dueDateString = `Due on ${formattedDueDate}`;

        const description = homework.description;

        const teacherAttachments = homework.teacher_attachments;
        
        titleElem.innerHTML = title;
        classDetailsElem.innerHTML = classHomeworkString;
        teacherDetailsElem.innerHTML = createdByString;
        setDateElem.innerHTML = setDateString;
        dueDateElem.innerHTML = dueDateString;
        descriptionElem.innerHTML = description;
        
        // Loop through each attachemnt and create an anchor to the file.
        for (const teacherAttachment of teacherAttachments) {
            fileUploadContainer.innerHTML +=
            `
            <div class="file-upload-container">
                <a target="_blank" href="${String(url)}/files/${teacherAttachment.file_uuid}">${teacherAttachment.original_filename}</a>
            </div>
            `;
        }

    } catch (error) {
        console.error(error)
    }
}

openSubmitModalButton.addEventListener("click", function() {
    submitHomeworkModal.showModal();
});

closeSubmitModalButton.addEventListener("click", function() {
    submitHomeworkModal.close();
});

textSubmissionTextarea.addEventListener("input", function() {
    // Reset height, so browser can calculate correct height even when content is removed.
    textSubmissionTextarea.style.height = "auto";
    // Set text box to height of content.
    textSubmissionTextarea.style.height = textSubmissionTextarea.scrollHeight + "px";
    // Get maximum characters allowed for input.
    const maxCharCountLength = textSubmissionCharCountParagraph.dataset.maxCharCount;

    // Get character count of text submission input.
    const textSubmissionCharCount = textSubmissionTextarea.value.length;
    textSubmissionCharCountParagraph.innerHTML = `(${textSubmissionCharCount}/${maxCharCountLength} characters)`;

    if (textSubmissionCharCount >= maxCharCountLength) {
        textSubmissionCharCountParagraph.style.color = "red";
    } else {
        textSubmissionCharCountParagraph.style.color = "";
    }
});

// Update file uploaded list when files selected change.
fileUploadSubmissionInput.addEventListener("change", function() {
    // Reset list of files so it is empty.
    filesUploadedSubmissionList.innerHTML = "";

    // Get file objects of input, so properties can be accessed.
    const filesUploaded = fileUploadSubmissionInput.files;

    for (const fileUploaded of filesUploaded) {
        filesUploadedSubmissionList.innerHTML +=
        `
        <li>${fileUploaded.name}</li>
        `;
    }
});

submitHomeworkButton.addEventListener("click", async function(event) {
    event.preventDefault();

    // URL needs origin before endpoint, slice off "/view" from current URL and add "/submissions".
    const url = `${String(new URL(window.location.pathname, window.location.origin)).slice(0, -5)}/submissions`;

    const textSubmission = textSubmissionTextarea.value;
    const filesUploaded = fileUploadSubmissionInput.files;

    const trimmedTextSubmission = textSubmission.trim();

    // If text submission is empty or only has whitespace or no files uploaded, deny upload.
    if (trimmedTextSubmission.length === 0 && filesUploaded.length === 0) {
        alert("Text submission must not be empty or at least one file must be uploaded.");
        return;
    }

    const formData = new FormData();

    if (filesUploaded.length > 0) {
        for (const fileUploaded of filesUploaded) {
            formData.append("files", fileUploaded);
        }
    }

    if (trimmedTextSubmission.length !== 0) {
        formData.append("submission_text", trimmedTextSubmission);
    }

    try {
        const response = await fetch(`${url}`, {
            "method": "POST",
            "body": formData
        });

        // If homework submitted sucessfully, close the modal form and display success alert.
        if (response.ok) {
            submitHomeworkModal.close();
            alert("Homework submitted successfully!");
        // If homework failed to submit, display alert with useful detail.
        } else {
            alert(`Homework failed to submit: ${response.json().detail}`);
        }

    } catch (error) {
        console.error(error)
    }
});


// Load specific homework details on page load.
loadHomework();