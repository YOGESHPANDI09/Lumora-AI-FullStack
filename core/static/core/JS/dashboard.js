// =======================================
// LUMORA AI - DASHBOARD.JS
// REAL AI IMAGE GENERATION (FULL MODAL)
// =======================================

// BACKEND URL
const BACKEND_URL = "https://lumora-ai-backend-lake.vercel.app";

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie) {
        document.cookie.split(";").forEach(cookie => {
            cookie = cookie.trim();
            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );
            }
        });
    }
    return cookieValue;
}

// =======================================
// UNIVERSAL DARK-NEON MODAL FUNCTIONS
// =======================================

function showSuccessModal(title, message, icon = "✅") {
    const modal = document.getElementById("lumoraUniversalModal");
    if (!modal) {
        alert(title + "\n\n" + message);
        return;
    }

    document.getElementById("lumoraModalIcon").textContent = icon;
    document.getElementById("lumoraModalTitle").textContent = title;
    document.getElementById("lumoraModalMsg").textContent = message;

    const okBtn = document.getElementById("lumoraModalOkBtn");
    const cancelBtn = document.getElementById("lumoraModalCancelBtn");
    okBtn.textContent = "Got it";
    cancelBtn.style.display = "none";
    okBtn.onclick = () => { modal.style.display = "none"; };

    modal.style.display = "flex";
}

function showConfirmModal(title, message, onConfirm, icon = "⚠️", okText = "Yes, Confirm") {
    const modal = document.getElementById("lumoraUniversalModal");
    if (!modal) {
        if (confirm(message) && typeof onConfirm === "function") onConfirm();
        return;
    }

    document.getElementById("lumoraModalIcon").textContent = icon;
    document.getElementById("lumoraModalTitle").textContent = title;
    document.getElementById("lumoraModalMsg").textContent = message;

    const okBtn = document.getElementById("lumoraModalOkBtn");
    const cancelBtn = document.getElementById("lumoraModalCancelBtn");
    okBtn.textContent = okText;
    cancelBtn.style.display = "inline-block";

    okBtn.onclick = () => {
        modal.style.display = "none";
        if (typeof onConfirm === "function") onConfirm();
    };
    cancelBtn.onclick = () => {
        modal.style.display = "none";
    };

    modal.style.display = "flex";
}

function showUnavailable(feature) {
    showSuccessModal(feature, "This feature is currently unavailable.", "🚧");
}

// =======================================
// SIDEBAR
// =======================================

const sidebarItems = document.querySelectorAll(".sidebar li");

if (sidebarItems[0]) {
    sidebarItems[0].addEventListener("click", function () {
        window.location.href = "/dashboard/";
    });
}

if (sidebarItems[2]) {
    sidebarItems[2].addEventListener("click", function () {
        window.location.href = "/history/";
    });
}

if (sidebarItems[3]) {
    sidebarItems[3].addEventListener("click", function () {
        window.location.href = "/settings/";
    });
}

// =======================================
// LOGOUT
// =======================================

const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {
    logoutBtn.addEventListener("click", function (e) {
        e.preventDefault();
        showConfirmModal(
            "Logout",
            "Are you sure you want to logout?",
            () => {
                window.location.href = "/logout/";
            },
            "🚪",
            "Logout"
        );
    });
}

// =======================================
// GENERATOR ELEMENTS
// =======================================

const generateBtn = document.getElementById("generateBtn");
const promptInput = document.getElementById("prompt");
const styleInput = document.getElementById("style");
const ratioInput = document.getElementById("ratio");
const resultContainer = document.getElementById("resultContainer");

// =======================================
// CREDITS
// =======================================

let credits = parseInt(localStorage.getItem("credits"), 10);

if (isNaN(credits)) {
    credits = 850;
    localStorage.setItem("credits", credits);
}

function updateCredits() {
    const creditCard = document.querySelector(".stats .card:last-child p");
    if (creditCard) {
        creditCard.textContent = credits;
    }
}

updateCredits();

// =======================================
// GENERATE IMAGE
// =======================================

if (generateBtn) {
    generateBtn.addEventListener("click", generateImage);
}

async function generateImage() {
    if (!promptInput || !styleInput || !ratioInput) {
        showSuccessModal("Error", "Generator inputs not found on this page.", "❌");
        return;
    }

    const prompt = promptInput.value.trim();
    const style = styleInput.value;
    const ratio = ratioInput.value;

    if (!prompt) {
        showSuccessModal("Lumora AI", "Please enter a prompt.", "⚠️");
        return;
    }

    if (credits < 10) {
        showSuccessModal("Low Credits", "Not enough credits to generate an image.", "⚡");
        return;
    }

    generateBtn.disabled = true;
    generateBtn.innerHTML = "✨ Generating...";

    try {
        const response = await fetch(BACKEND_URL + "/generate-image", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                prompt: prompt,
                style: style,
                ratio: ratio
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            showSuccessModal("Error", data.message || "Image generation failed.", "⚠️");
            return;
        }

        credits -= 10;
        localStorage.setItem("credits", credits);
        updateCredits();

        const now = new Date();
        const imageData = {
            id: Date.now(),
            prompt: prompt,
            style: style,
            ratio: ratio,
            image: data.image,
            date: now.toLocaleDateString(),
            time: now.toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit"
            })
        };

        try {
            const csrfToken = document.querySelector(
                '[name=csrfmiddlewaretoken]'
            )?.value || getCookie("csrftoken");

            const saveResponse = await fetch("/save-generated-image/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken || ""
                },
                body: JSON.stringify(imageData)
            });

            const saveResult = await saveResponse.json();

            if (!saveResponse.ok || !saveResult.success) {
                console.error("Image save failed:", saveResult);
                showSuccessModal("Warning", "Image generated, but failed to save to history.", "⚠️");
            }
        } catch (saveError) {
            console.error("Save History Error:", saveError);
        }

        displayCard(imageData);
        promptInput.value = "";
        showSuccessModal("Lumora AI", "Image generated successfully!", "✅");

    } catch (error) {
        console.error("Generation Error:", error);
        showSuccessModal(
            "Connection Error",
            "Cannot connect to Lumora AI backend. Please make sure the server is running.",
            "❌"
        );
    } finally {
        generateBtn.disabled = false;
        generateBtn.innerHTML = "Generate Image";
    }
}

// =======================================
// DISPLAY IMAGE CARD
// =======================================

function displayCard(data) {
    if (!resultContainer) {
        return;
    }

    const card = document.createElement("div");
    card.className = "result-card";
    card.setAttribute("data-id", data.id);

    card.innerHTML = `
        <img
            src="${data.image}"
            alt="Generated AI Image"
        >
        <h3>${escapeHTML(data.prompt)}</h3>
        <p><strong>Style:</strong> ${escapeHTML(data.style)}</p>
        <p><strong>Ratio:</strong> ${escapeHTML(data.ratio)}</p>
        <p>${escapeHTML(data.date)} • ${escapeHTML(data.time)}</p>
        <div class="card-buttons">
            <button class="download-btn" data-id="${data.id}">
                Download
            </button>
            <button class="delete-btn" data-id="${data.id}">
                Delete
            </button>
        </div>
    `;

    const downloadButton = card.querySelector(".download-btn");
    const deleteButton = card.querySelector(".delete-btn");

    downloadButton.addEventListener("click", function () {
        downloadImage(data.image);
    });

    deleteButton.addEventListener("click", function () {
        deleteImage(card);
    });

    resultContainer.prepend(card);
}

// =======================================
// ESCAPE HTML
// =======================================

function escapeHTML(text) {
    const div = document.createElement("div");
    div.textContent = text == null ? "" : String(text);
    return div.innerHTML;
}

// =======================================
// DELETE IMAGE
// =======================================

function deleteImage(cardElement) {
    showConfirmModal(
        "Delete Image",
        "Delete this generated image from view?",
        () => {
            if (cardElement) {
                cardElement.remove();
            }
        },
        "🗑️",
        "Delete"
    );
}

// =======================================
// DOWNLOAD IMAGE
// =======================================

function downloadImage(imageData) {
    const link = document.createElement("a");
    link.href = imageData;
    link.download = "LumoraAI_Image.png";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// =======================================
// TOP CREATE WITH AI
// =======================================

const topPrompt = document.querySelector(".prompt-card textarea");
const topButtons = document.querySelectorAll(".prompt-card .buttons button");

if (topButtons[0]) {
    topButtons[0].addEventListener("click", function () {
        if (!topPrompt) {
            return;
        }

        const topText = topPrompt.value.trim();

        if (!topText) {
            showSuccessModal("Lumora AI", "Please enter a prompt.", "⚠️");
            return;
        }

        if (promptInput) {
            promptInput.value = topText;
        }

        document
            .querySelector(".generator-section")
            ?.scrollIntoView({ behavior: "smooth" });

        setTimeout(function () {
            generateImage();
        }, 500);
    });
}

if (topButtons[1]) {
    topButtons[1].addEventListener("click", function () {
        showUnavailable("AI Video Generation");
    });
}
