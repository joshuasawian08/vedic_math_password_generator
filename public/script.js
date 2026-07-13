"use strict";


/* ============================================================
   VEDICPASSGEN — FRONTEND APPLICATION
   ============================================================ */


const lengthSlider =
    document.getElementById("password-length");

const lengthValue =
    document.getElementById("length-value");

const securityLevel =
    document.getElementById("security-level");

const generateButton =
    document.getElementById("generate-button");

const generateButtonText =
    document.getElementById("generate-button-text");

const generatedPassword =
    document.getElementById("generated-password");

const copyButton =
    document.getElementById("copy-button");

const levelResult =
    document.getElementById("level-result");

const lengthResult =
    document.getElementById("length-result");

const entropyResult =
    document.getElementById("entropy-result");

const ratingResult =
    document.getElementById("rating-result");

const groverResult =
    document.getElementById("grover-result");

const errorMessage =
    document.getElementById("error-message");

const architectureToggle =
    document.getElementById("architecture-toggle");

const architectureContent =
    document.getElementById("architecture-content");

const architectureIcon =
    document.getElementById("architecture-icon");


/* ============================================================
   CONFIGURATION
   ============================================================ */


const MIN_LENGTH = 12;
const MAX_LENGTH = 128;
const DEFAULT_LENGTH = 16;


/* ============================================================
   SLIDER
   ============================================================ */


function updateSlider() {

    const value = Number(lengthSlider.value);
    const min = Number(lengthSlider.min);
    const max = Number(lengthSlider.max);

    const percentage =
        ((value - min) / (max - min)) * 100;


    lengthValue.textContent = value;


    lengthSlider.style.background = `
        linear-gradient(
            to right,
            var(--gold) 0%,
            var(--gold) ${percentage}%,
            #586273 ${percentage}%,
            #586273 100%
        )
    `;

}


/* ============================================================
   ERRORS
   ============================================================ */


function showError(message) {

    errorMessage.textContent = message;
    errorMessage.hidden = false;

}


function hideError() {

    errorMessage.textContent = "";
    errorMessage.hidden = true;

}


/* ============================================================
   LOADING STATE
   ============================================================ */


function setLoading(isLoading) {

    generateButton.disabled = isLoading;


    generateButtonText.textContent = isLoading
        ? "Generating Secure Password..."
        : "Generate Secure Password";

}


/* ============================================================
   RESET RESULTS
   ============================================================ */


function resetResults() {

    generatedPassword.value = "";

    levelResult.textContent = "—";
    lengthResult.textContent = "—";
    entropyResult.textContent = "—";
    ratingResult.textContent = "—";
    groverResult.textContent = "—";

    ratingResult.style.color = "";

    copyButton.disabled = true;

}


/* ============================================================
   RATING STYLE
   ============================================================ */


function updateRatingStyle(rating) {

    ratingResult.style.color = "";


    switch (rating) {

        case "Very Strong":

            ratingResult.style.color =
                "var(--success)";

            break;


        case "Strong":

            ratingResult.style.color =
                "var(--success)";

            break;


        case "Moderate":

            ratingResult.style.color =
                "var(--gold-light)";

            break;


        case "Weak":

            ratingResult.style.color =
                "var(--danger)";

            break;

    }

}


/* ============================================================
   GENERATE PASSWORD
   ============================================================ */


async function generatePassword() {

    hideError();


    const length = Number(lengthSlider.value);


    if (
        !Number.isInteger(length) ||
        length < MIN_LENGTH ||
        length > MAX_LENGTH
    ) {

        showError(
            `Password length must be between ${MIN_LENGTH} and ${MAX_LENGTH}.`
        );

        return;

    }


    setLoading(true);


    try {

        const response = await fetch(
            "/api/generate",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    length: length
                })
            }
        );


        let data;


        try {

            data = await response.json();

        } catch {

            throw new Error(
                "The server returned an invalid response."
            );

        }


        if (!response.ok) {

            throw new Error(
                data.error ||
                `Request failed with status ${response.status}.`
            );

        }


        if (
            typeof data.password !== "string" ||
            data.password.length === 0
        ) {

            throw new Error(
                "The server did not return a valid password."
            );

        }


        /* -----------------------------------------------
           PASSWORD
           ----------------------------------------------- */


        generatedPassword.value =
            data.password;

        copyButton.disabled = false;


        /* -----------------------------------------------
           METRICS
           ----------------------------------------------- */


        levelResult.textContent =
            data.level || securityLevel.value;


        lengthResult.textContent =
            data.length ?? data.password.length;


        if (
            Number.isFinite(
                Number(data.entropy_bits)
            )
        ) {

            entropyResult.textContent =
                `${Number(data.entropy_bits).toFixed(2)} bits`;

        } else {

            entropyResult.textContent = "—";

        }


        ratingResult.textContent =
            data.rating || "—";


        updateRatingStyle(data.rating);


        /* -----------------------------------------------
           GROVER SEARCH ESTIMATE
           ----------------------------------------------- */


        if (
            Number.isFinite(
                Number(data.grover_estimate_bits)
            )
        ) {

            groverResult.textContent =
                `${Number(
                    data.grover_estimate_bits
                ).toFixed(2)} bits`;

        } else {

            groverResult.textContent = "—";

        }


    } catch (error) {

        console.error(
            "[VedicPassGen Frontend Error]",
            error
        );


        showError(
            error instanceof Error
                ? error.message
                : "An unexpected error occurred."
        );


    } finally {

        setLoading(false);

    }

}


/* ============================================================
   COPY PASSWORD
   ============================================================ */


async function copyPassword() {

    const password = generatedPassword.value;


    if (!password) {
        return;
    }


    const originalText = copyButton.textContent;


    try {

        if (
            navigator.clipboard &&
            window.isSecureContext
        ) {

            await navigator.clipboard.writeText(
                password
            );

        } else {

            generatedPassword.removeAttribute(
                "readonly"
            );


            generatedPassword.select();


            generatedPassword.setSelectionRange(
                0,
                generatedPassword.value.length
            );


            const copied =
                document.execCommand("copy");


            generatedPassword.setAttribute(
                "readonly",
                ""
            );


            if (!copied) {

                throw new Error(
                    "Copy operation failed."
                );

            }

        }


        copyButton.textContent = "Copied!";


        setTimeout(() => {

            copyButton.textContent =
                originalText;

        }, 1500);


    } catch (error) {

        console.error(
            "[VedicPassGen Copy Error]",
            error
        );


        showError(
            "Could not copy automatically. Please copy the password manually."
        );

    }

}


/* ============================================================
   RESEARCH ARCHITECTURE TOGGLE
   ============================================================ */


function toggleArchitecture() {

    const isExpanded =
        architectureToggle.getAttribute(
            "aria-expanded"
        ) === "true";


    const newState = !isExpanded;


    architectureToggle.setAttribute(
        "aria-expanded",
        String(newState)
    );


    architectureContent.hidden =
        !newState;


    architectureIcon.textContent =
        newState ? "×" : "+";

}


/* ============================================================
   KEYBOARD ACCESSIBILITY
   ============================================================ */


document.addEventListener(
    "keydown",
    (event) => {

        if (
            (event.ctrlKey || event.metaKey) &&
            event.key === "Enter"
        ) {

            event.preventDefault();

            generatePassword();

        }

    }
);


/* ============================================================
   EVENT LISTENERS
   ============================================================ */


lengthSlider.addEventListener(
    "input",
    updateSlider
);


generateButton.addEventListener(
    "click",
    generatePassword
);


copyButton.addEventListener(
    "click",
    copyPassword
);


architectureToggle.addEventListener(
    "click",
    toggleArchitecture
);


/* ============================================================
   INITIALIZE
   ============================================================ */


function initializeApp() {

    lengthSlider.min = MIN_LENGTH;
    lengthSlider.max = MAX_LENGTH;


    const currentLength =
        Number(lengthSlider.value);


    if (
        currentLength < MIN_LENGTH ||
        currentLength > MAX_LENGTH
    ) {

        lengthSlider.value =
            DEFAULT_LENGTH;

    }


    updateSlider();

    resetResults();

    hideError();

}


/* ============================================================
   START APPLICATION
   ============================================================ */


initializeApp();