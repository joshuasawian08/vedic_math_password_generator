"use strict";


/* ============================================================
   VEDICPASSGEN — FRONTEND APPLICATION
   ============================================================ */


/* ============================================================
   CONFIGURATION
   ============================================================ */

const CONFIG = Object.freeze({

    API_GENERATE: "/api/generate",

    API_HEALTH: "/api/health",

    MIN_LENGTH: 12,

    MAX_LENGTH: 128,

    DEFAULT_LENGTH: 16,

    ENTROPY_SCALE_MAX: 256,

    REQUEST_TIMEOUT: 15000,

    COPY_RESET_DELAY: 1800

});


/* ============================================================
   DOM REFERENCES
   IMPORTANT: ALL IDS MATCH index.html
   ============================================================ */

const DOM = {

    /* Password length */

    lengthSlider:
        document.getElementById("password-length"),

    lengthValue:
        document.getElementById("length-value"),


    /* Generate button */

    generateButton:
        document.getElementById("generate-button"),

    generateButtonText:
        document.getElementById("generate-button-text"),


    /* Password output */

    passwordOutput:
        document.getElementById("generated-password"),

    copyButton:
        document.getElementById("copy-button"),


    /* Quick metrics */

    metricLevel:
        document.getElementById("level-result"),

    metricLength:
        document.getElementById("length-result"),


    /* Security analysis */

    metricEntropy:
        document.getElementById("entropy-result"),

    metricRating:
        document.getElementById("rating-result"),

    groverEstimate:
        document.getElementById("grover-result"),


    /* Entropy visualization */

    entropyProgress:
        document.getElementById("entropy-progress"),

    entropyMarker:
        document.getElementById("entropy-marker"),

    strengthScaleLabel:
        document.getElementById("strength-scale-label"),


    /* Error message */

    errorMessage:
        document.getElementById("error-message"),


    /* Accessibility */

    announcement:
        document.getElementById("generation-announcement")

};


/* ============================================================
   APPLICATION STATE
   ============================================================ */

const state = {

    isGenerating: false,

    currentPassword: "",

    lastResult: null,

    apiAvailable: true

};


/* ============================================================
   APPLICATION INITIALIZATION
   ============================================================ */

document.addEventListener(
    "DOMContentLoaded",
    initializeApplication
);


function initializeApplication() {

    const validDOM = validateRequiredElements();

    if (!validDOM) {

        console.error(
            "[VedicPassGen] Application initialization failed."
        );

        return;
    }


    initializeLengthSlider();

    initializeGenerateButton();

    initializeCopyButton();

    initializeKeyboardShortcuts();

    resetInterface();

    checkApiHealth();

}


/* ============================================================
   VALIDATE REQUIRED DOM ELEMENTS
   ============================================================ */

function validateRequiredElements() {

    const requiredElements = [

        "lengthSlider",

        "lengthValue",

        "generateButton",

        "passwordOutput",

        "copyButton"

    ];


    const missingElements = requiredElements.filter(

        key => !DOM[key]

    );


    if (missingElements.length > 0) {

        console.error(

            "[VedicPassGen] Missing required DOM elements:",

            missingElements

        );

        return false;

    }


    return true;

}


/* ============================================================
   LENGTH SLIDER INITIALIZATION
   ============================================================ */

function initializeLengthSlider() {

    DOM.lengthSlider.min =
        String(CONFIG.MIN_LENGTH);

    DOM.lengthSlider.max =
        String(CONFIG.MAX_LENGTH);


    const currentValue =
        Number(DOM.lengthSlider.value);


    if (
        !Number.isInteger(currentValue) ||
        currentValue < CONFIG.MIN_LENGTH ||
        currentValue > CONFIG.MAX_LENGTH
    ) {

        DOM.lengthSlider.value =
            String(CONFIG.DEFAULT_LENGTH);

    }


    updateLengthDisplay();


    DOM.lengthSlider.addEventListener(

        "input",

        updateLengthDisplay

    );

}


/* ============================================================
   UPDATE LENGTH DISPLAY
   ============================================================ */

function updateLengthDisplay() {

    const value =
        Number(DOM.lengthSlider.value);


    DOM.lengthValue.textContent =
        String(value);


    updateSliderBackground(value);

}


/* ============================================================
   SLIDER PROGRESS VISUALIZATION
   ============================================================ */

function updateSliderBackground(value) {

    const min =
        Number(DOM.lengthSlider.min);


    const max =
        Number(DOM.lengthSlider.max);


    const percentage =

        ((value - min) / (max - min)) * 100;


    DOM.lengthSlider.style.background = `

        linear-gradient(

            to right,

            #e2ad3f 0%,

            #f4cf70 ${percentage}%,

            #526078 ${percentage}%,

            #526078 100%

        )

    `;

}


/* ============================================================
   GENERATE BUTTON
   ============================================================ */

function initializeGenerateButton() {

    DOM.generateButton.addEventListener(

        "click",

        generateSecurePassword

    );

}


/* ============================================================
   GENERATE SECURE PASSWORD
   ============================================================ */

async function generateSecurePassword() {

    if (state.isGenerating) {

        return;

    }


    const length =
        getValidatedPasswordLength();


    if (length === null) {

        return;

    }


    clearError();


    setGeneratingState(true);


    try {

        const result =
            await requestGeneratedPassword(length);


        validateApiResponse(result);


        state.currentPassword =
            result.password;


        state.lastResult =
            result;


        updatePasswordDisplay(result);


        updateSecurityMetrics(result);


        updateEntropyVisualization(result);


        announceSuccessfulGeneration();


    } catch (error) {

        console.error(

            "[VedicPassGen] Password generation failed:",

            error

        );


        handleGenerationError(error);


    } finally {

        setGeneratingState(false);

    }

}


/* ============================================================
   VALIDATE PASSWORD LENGTH
   ============================================================ */

function getValidatedPasswordLength() {

    if (!DOM.lengthSlider) {

        showError(

            "Password length control is unavailable."

        );

        return null;

    }


    const length =
        Number(DOM.lengthSlider.value);


    if (!Number.isInteger(length)) {

        showError(

            "Password length must be a valid integer."

        );

        return null;

    }


    if (
        length < CONFIG.MIN_LENGTH ||
        length > CONFIG.MAX_LENGTH
    ) {

        showError(

            `Password length must be between ` +
            `${CONFIG.MIN_LENGTH} and ` +
            `${CONFIG.MAX_LENGTH}.`

        );

        return null;

    }


    return length;

}


/* ============================================================
   API REQUEST
   ============================================================ */

async function requestGeneratedPassword(length) {

    const controller =
        new AbortController();


    const timeoutId = setTimeout(

        () => controller.abort(),

        CONFIG.REQUEST_TIMEOUT

    );


    try {

        const response = await fetch(

            CONFIG.API_GENERATE,

            {

                method: "POST",


                headers: {

                    "Content-Type":
                        "application/json",

                    "Accept":
                        "application/json"

                },


                body: JSON.stringify({

                    length: length

                }),


                signal: controller.signal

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

                `Server request failed with status ` +
                `${response.status}.`

            );

        }


        return data;


    } catch (error) {


        if (error.name === "AbortError") {

            throw new Error(

                "The generation request timed out. " +
                "Please try again."

            );

        }


        if (
            error instanceof TypeError &&
            error.message.includes("fetch")
        ) {

            throw new Error(

                "Unable to connect to the VedicPassGen API. " +
                "Make sure the Flask server is running."

            );

        }


        throw error;


    } finally {

        clearTimeout(timeoutId);

    }

}


/* ============================================================
   VALIDATE API RESPONSE
   ============================================================ */

function validateApiResponse(result) {

    if (
        !result ||
        typeof result !== "object"
    ) {

        throw new Error(

            "The server returned an invalid result."

        );

    }


    if (
        typeof result.password !== "string" ||
        result.password.length === 0
    ) {

        throw new Error(

            "The server did not return a valid password."

        );

    }


    if (
        typeof result.entropy_bits !== "number" ||
        !Number.isFinite(result.entropy_bits)
    ) {

        throw new Error(

            "The server returned invalid entropy information."

        );

    }

}


/* ============================================================
   UPDATE PASSWORD DISPLAY
   ============================================================ */

function updatePasswordDisplay(result) {

    DOM.passwordOutput.value =
        result.password;


    DOM.passwordOutput.classList.remove(

        "password-generated"

    );


    void DOM.passwordOutput.offsetWidth;


    DOM.passwordOutput.classList.add(

        "password-generated"

    );


    DOM.copyButton.disabled = false;

}


/* ============================================================
   UPDATE SECURITY METRICS
   ============================================================ */

function updateSecurityMetrics(result) {

    updateText(

        DOM.metricLevel,

        result.level || "Vedic-Enhanced"

    );


    updateText(

        DOM.metricLength,

        String(

            result.length ??
            result.password.length

        )

    );


    updateText(

        DOM.metricEntropy,

        `${formatNumber(
            result.entropy_bits,
            2
        )} bits`

    );


    updateText(

        DOM.metricRating,

        result.rating || "—"

    );


    updateText(

        DOM.groverEstimate,

        formatGroverEstimate(

            result.grover_estimate_bits

        )

    );


    applyRatingStyle(

        DOM.metricRating,

        result.rating

    );

}


/* ============================================================
   FORMAT GROVER ESTIMATE
   ============================================================ */

function formatGroverEstimate(bits) {

    if (
        typeof bits !== "number" ||
        !Number.isFinite(bits)
    ) {

        return "—";

    }


    return (

        `≈ 2^${formatNumber(bits, 2)} operations`

    );

}


/* ============================================================
   ENTROPY VISUALIZATION
   ============================================================ */

function updateEntropyVisualization(result) {

    const entropy =
        Number(result.entropy_bits);


    if (!Number.isFinite(entropy)) {

        return;

    }


    const percentage = Math.min(

        Math.max(

            (
                entropy /
                CONFIG.ENTROPY_SCALE_MAX
            ) * 100,

            0

        ),

        100

    );


    if (DOM.entropyProgress) {

        DOM.entropyProgress.style.width =
            `${percentage}%`;

    }


    if (DOM.entropyMarker) {

        DOM.entropyMarker.style.left =
            `${percentage}%`;


        DOM.entropyMarker.style.opacity =
            "1";

    }


    if (DOM.strengthScaleLabel) {

        DOM.strengthScaleLabel.textContent =
            result.rating || "Unknown";


        DOM.strengthScaleLabel.dataset.rating =
            normalizeRating(result.rating);

    }

}


/* ============================================================
   RATING STYLING
   ============================================================ */

function applyRatingStyle(element, rating) {

    if (!element) {

        return;

    }


    element.removeAttribute(

        "data-rating"

    );


    const normalizedRating =
        normalizeRating(rating);


    if (normalizedRating) {

        element.dataset.rating =
            normalizedRating;

    }

}


function normalizeRating(rating) {

    if (typeof rating !== "string") {

        return "";

    }


    return rating

        .trim()

        .toLowerCase()

        .replace(/\s+/g, "-");

}


/* ============================================================
   COPY BUTTON
   ============================================================ */

function initializeCopyButton() {

    DOM.copyButton.addEventListener(

        "click",

        copyPasswordToClipboard

    );

}


/* ============================================================
   COPY PASSWORD
   ============================================================ */

async function copyPasswordToClipboard() {

    const password =
        state.currentPassword;


    if (!password) {

        return;

    }


    try {

        await copyText(password);


        showCopySuccess();


    } catch (error) {

        console.error(

            "[VedicPassGen] Copy failed:",

            error

        );


        showError(

            "Unable to copy the password automatically. " +
            "Please select and copy it manually."

        );

    }

}


/* ============================================================
   COPY TEXT WITH FALLBACK
   ============================================================ */

async function copyText(text) {

    if (
        navigator.clipboard &&
        window.isSecureContext
    ) {

        await navigator.clipboard.writeText(text);

        return;

    }


    fallbackCopyText(text);

}


function fallbackCopyText(text) {

    const temporaryTextArea =
        document.createElement("textarea");


    temporaryTextArea.value =
        text;


    temporaryTextArea.setAttribute(

        "readonly",

        ""

    );


    temporaryTextArea.style.position =
        "fixed";


    temporaryTextArea.style.opacity =
        "0";


    temporaryTextArea.style.pointerEvents =
        "none";


    document.body.appendChild(

        temporaryTextArea

    );


    temporaryTextArea.select();


    const successful =
        document.execCommand("copy");


    temporaryTextArea.remove();


    if (!successful) {

        throw new Error(

            "Fallback clipboard operation failed."

        );

    }

}


/* ============================================================
   COPY SUCCESS STATE
   ============================================================ */

function showCopySuccess() {

    const originalHTML =
        DOM.copyButton.innerHTML;


    DOM.copyButton.innerHTML = `

        <span
            class="copy-icon"
            aria-hidden="true"
        >
            ✓
        </span>

        <span>
            Copied
        </span>

    `;


    DOM.copyButton.classList.add(

        "copy-success"

    );


    setTimeout(() => {

        DOM.copyButton.innerHTML =
            originalHTML;


        DOM.copyButton.classList.remove(

            "copy-success"

        );

    }, CONFIG.COPY_RESET_DELAY);

}


/* ============================================================
   GENERATING STATE
   ============================================================ */

function setGeneratingState(isGenerating) {

    state.isGenerating =
        isGenerating;


    DOM.generateButton.disabled =
        isGenerating;


    if (isGenerating) {

        DOM.generateButton.dataset.originalHtml =
            DOM.generateButton.innerHTML;


        DOM.generateButton.innerHTML = `

            <span
                class="button-icon generating-spinner"
                aria-hidden="true"
            >
                ◌
            </span>

            <span>
                Generating Secure Password...
            </span>

        `;


        DOM.generateButton.classList.add(

            "is-generating"

        );


    } else {


        const originalHTML =

            DOM.generateButton.dataset.originalHtml;


        if (originalHTML) {

            DOM.generateButton.innerHTML =
                originalHTML;


            delete DOM.generateButton
                .dataset.originalHtml;

        }


        DOM.generateButton.classList.remove(

            "is-generating"

        );

    }

}


/* ============================================================
   ERROR HANDLING
   ============================================================ */

function handleGenerationError(error) {

    let message =

        "Unable to generate a secure password. " +
        "Please try again.";


    if (
        error &&
        typeof error.message === "string" &&
        error.message.trim()
    ) {

        message =
            error.message;

    }


    showError(message);

}


function showError(message) {

    if (!DOM.errorMessage) {

        console.error(

            "[VedicPassGen]",

            message

        );

        return;

    }


    DOM.errorMessage.textContent =
        message;


    DOM.errorMessage.hidden =
        false;


    DOM.errorMessage.setAttribute(

        "role",

        "alert"

    );

}


function clearError() {

    if (!DOM.errorMessage) {

        return;

    }


    DOM.errorMessage.textContent =
        "";


    DOM.errorMessage.hidden =
        true;

}


/* ============================================================
   RESET INTERFACE
   ============================================================ */

function resetInterface() {

    state.currentPassword =
        "";


    state.lastResult =
        null;


    DOM.passwordOutput.value =
        "";


    DOM.copyButton.disabled =
        true;


    updateText(

        DOM.metricLevel,

        "—"

    );


    updateText(

        DOM.metricLength,

        "—"

    );


    updateText(

        DOM.metricEntropy,

        "—"

    );


    updateText(

        DOM.metricRating,

        "—"

    );


    updateText(

        DOM.groverEstimate,

        "—"

    );


    if (DOM.entropyProgress) {

        DOM.entropyProgress.style.width =
            "0%";

    }


    if (DOM.entropyMarker) {

        DOM.entropyMarker.style.left =
            "0%";


        DOM.entropyMarker.style.opacity =
            "0";

    }


    if (DOM.strengthScaleLabel) {

        DOM.strengthScaleLabel.textContent =
            "Awaiting generation";


        DOM.strengthScaleLabel.removeAttribute(

            "data-rating"

        );

    }


    clearError();

}


/* ============================================================
   KEYBOARD SHORTCUTS
   ============================================================ */

function initializeKeyboardShortcuts() {

    document.addEventListener(

        "keydown",

        handleKeyboardShortcut

    );

}


function handleKeyboardShortcut(event) {

    if (
        event.ctrlKey &&
        event.key === "Enter"
    ) {

        event.preventDefault();


        generateSecurePassword();

    }

}


/* ============================================================
   API HEALTH CHECK
   ============================================================ */

async function checkApiHealth() {

    const controller =
        new AbortController();


    const timeoutId = setTimeout(

        () => controller.abort(),

        5000

    );


    try {

        const response = await fetch(

            CONFIG.API_HEALTH,

            {

                method: "GET",

                headers: {

                    "Accept":
                        "application/json"

                },

                signal: controller.signal

            }

        );


        state.apiAvailable =
            response.ok;


        if (!response.ok) {

            console.warn(

                "[VedicPassGen] API health check failed."

            );

        }


    } catch (error) {

        state.apiAvailable =
            false;


        console.warn(

            "[VedicPassGen] API health check unavailable:",

            error.message

        );


    } finally {

        clearTimeout(timeoutId);

    }

}


/* ============================================================
   SUCCESS ANNOUNCEMENT
   ============================================================ */

function announceSuccessfulGeneration() {

    if (!DOM.announcement) {

        return;

    }


    DOM.announcement.textContent =

        "A new secure password has been generated.";


    setTimeout(() => {

        DOM.announcement.textContent =
            "";

    }, 2000);

}


/* ============================================================
   HELPER — UPDATE TEXT
   ============================================================ */

function updateText(element, value) {

    if (!element) {

        return;

    }


    element.textContent =
        value ?? "—";

}


/* ============================================================
   HELPER — FORMAT NUMBER
   ============================================================ */

function formatNumber(value, decimals = 2) {

    const number =
        Number(value);


    if (!Number.isFinite(number)) {

        return "—";

    }


    return number.toFixed(decimals);

}