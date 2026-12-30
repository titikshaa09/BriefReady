const requirementInput = document.getElementById("requirementInput");
const analyzeButton = document.getElementById("analyzeButton");
const characterCount = document.getElementById("characterCount");
const statusMessage = document.getElementById("statusMessage");

const resultsSection = document.getElementById("resultsSection");

requirementInput.addEventListener("input", () => {
    characterCount.textContent =
        `${requirementInput.value.length} / 10,000 characters`;
});

analyzeButton.addEventListener("click", analyzeRequirement);


async function analyzeRequirement() {
    const requirement = requirementInput.value;

    if (!requirement.trim()) {
        statusMessage.textContent = "Please enter a project request first.";
        statusMessage.style.color = "#dc2626";
        return;
    }

    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analysing...";
    statusMessage.textContent = "Analysing your project request...";
    statusMessage.style.color = "#4338ca";

    resultsSection.hidden = true;

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ requirement })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Analysis failed.");
        }

        displayResults(data);

        statusMessage.textContent = "Analysis completed successfully.";
        statusMessage.style.color = "#15803d";

    } catch (error) {
        statusMessage.textContent = error.message;
        statusMessage.style.color = "#dc2626";

    } finally {
        analyzeButton.disabled = false;
        analyzeButton.textContent = "Analyse Request →";
    }
}


function addListItems(elementId, items) {
    const list = document.getElementById(elementId);
    list.replaceChildren();

    items.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
    });
}


function displayResults(data) {
    const brief = data.project_brief;

    document.getElementById("summaryText").textContent =
        brief.project_overview;

    document.getElementById("projectGoalText").textContent =
        brief.project_goal;

    addListItems("targetUsersList", brief.target_users);
    addListItems("proposedScopeList", brief.proposed_scope);
    addListItems("definitionOfDoneList", brief.definition_of_done);

    document.getElementById("resultStatus").textContent =
        data.status.replaceAll("_", " ");

    // Confirmed Requirements
    const confirmedContainer = document.getElementById(
        "confirmedRequirementsContainer"
    );
    confirmedContainer.replaceChildren();

    data.confirmed_requirements.forEach(item => {
        const card = document.createElement("article");
        card.className = "finding-card";

        const heading = document.createElement("h3");
        heading.textContent = item.requirement;

        const evidence = document.createElement("p");
        evidence.textContent = `Evidence: ${item.evidence}`;

        card.append(heading, evidence);
        confirmedContainer.appendChild(card);
    });

    // Unclear Requirements
    const unclearContainer = document.getElementById(
        "unclearRequirementsContainer"
    );
    unclearContainer.replaceChildren();

    data.unclear_requirements.forEach(item => {
        const card = document.createElement("article");
        card.className = "finding-card";

        const heading = document.createElement("h3");
        heading.textContent = item.requirement;

        const explanation = document.createElement("p");
        explanation.textContent = `Explanation: ${item.explanation}`;

        const questionList = document.createElement("ul");

        item.clarification_questions.forEach(question => {
            const li = document.createElement("li");
            li.textContent = question;
            questionList.appendChild(li);
        });

        card.append(heading, explanation, questionList);
        unclearContainer.appendChild(card);
    });

    // Missing Information
    const missingContainer = document.getElementById(
        "missingInformationContainer"
    );
    missingContainer.replaceChildren();

    data.missing_information.forEach(item => {
        const card = document.createElement("article");
        card.className = "finding-card";

        const heading = document.createElement("h3");
        heading.textContent = item.information_needed;

        const reason = document.createElement("p");
        reason.textContent = `Why it is needed: ${item.reason}`;

        const question = document.createElement("p");
        question.textContent =
            `Question: ${item.clarification_question}`;

        card.append(heading, reason, question);
        missingContainer.appendChild(card);
    });

    addListItems(
        "clientQuestionsList",
        data.client_clarification_questions
    );

    document.getElementById("uncertaintyLevel").textContent =
        `Level: ${data.uncertainty.level}`;

    document.getElementById("uncertaintyReason").textContent =
        data.uncertainty.reason;

    addListItems("limitationsList", data.limitations);

    resultsSection.hidden = false;

    resultsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}