// =======================================
// LUMORA AI - HISTORY.JS
// DATABASE BASED HISTORY
// =======================================

// Elements
const historyContainer = document.getElementById("historyContainer");
const emptyHistory = document.getElementById("emptyHistory");
const searchInput = document.getElementById("searchInput");
const clearHistoryBtn = document.getElementById("clearHistory");
const logoutBtn = document.getElementById("logoutBtn");

// Load images from Django
const historyData = document.getElementById("history-data");

let generatedImages = [];
if (historyData) {
    try {
        generatedImages = JSON.parse(historyData.textContent || "[]");
    } catch (e) {
        console.error("Failed to parse history data:", e);
        generatedImages = [];
    }
}

// CSRF Cookie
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

    return cookieValue || "";
}

// Display History
function displayHistory(images) {
    if (!historyContainer || !emptyHistory) {
        return;
    }

    historyContainer.innerHTML = "";

    if (!images || images.length === 0) {
        historyContainer.style.display = "none";
        emptyHistory.style.display = "block";
        return;
    }

    historyContainer.style.display = "grid";
    emptyHistory.style.display = "none";

    images.forEach(image => {
        const card = document.createElement("div");
        card.className = "history-card";

        const img = document.createElement("img");
        img.src = image.image || image.image_url || "";
        img.alt = "AI Image";

        const content = document.createElement("div");
        content.className = "history-content";

        const title = document.createElement("h3");
        title.textContent = image.prompt || "Untitled";

        const style = document.createElement("p");
        style.textContent = "Style: " + (image.style || "Default");

        const ratio = document.createElement("p");
        ratio.textContent = "Ratio: " + (image.ratio || "1:1");

        const date = document.createElement("p");
        date.textContent = "Date: " + (image.date || "");

        const time = document.createElement("p");
        time.textContent = "Time: " + (image.time || "");

        const buttons = document.createElement("div");
        buttons.className = "history-buttons";

        const downloadBtn = document.createElement("button");
        downloadBtn.className = "download-btn";
        downloadBtn.textContent = "Download";

        downloadBtn.addEventListener("click", () => {
            downloadImage(img.src);
        });

        const deleteBtn = document.createElement("button");
        deleteBtn.className = "delete-btn";
        deleteBtn.textContent = "Delete";

        deleteBtn.addEventListener("click", () => {
            deleteImage(image.id);
        });

        buttons.append(downloadBtn, deleteBtn);

        content.append(
            title,
            style,
            ratio,
            date,
            time,
            buttons
        );

        card.append(img, content);
        historyContainer.appendChild(card);
    });
}

// Initial Display
displayHistory(generatedImages);

// Search
if (searchInput) {
    searchInput.addEventListener("keyup", function () {
        const value = this.value.toLowerCase();

        const filtered = generatedImages.filter(image =>
            (image.prompt || "").toLowerCase().includes(value)
        );

        displayHistory(filtered);
    });
}

// Delete One
// Delete One
function deleteImage(id) {
    showConfirmModal(
        "Delete Image",
        "Delete this image?",
        async () => {
            try {
                const response = await fetch(
                    `/delete-generated-image/${id}/`,
                    {
                        method: "POST",
                        headers: {
                            "X-CSRFToken": getCookie("csrftoken")
                        }
                    }
                );

                const result = await response.json();

                if (!response.ok || !result.success) {
                    throw new Error(result.message || "Delete failed");
                }

                generatedImages = generatedImages.filter(
                    image => image.id !== id
                );

                displayHistory(generatedImages);

            } catch (error) {
                console.error("Delete Error:", error);
                showSuccessModal("Error", "Unable to delete image.", "❌");
            }
        },
        "🗑️",
        "Delete"
    );
}


// C// Clear All
if (clearHistoryBtn) {
    clearHistoryBtn.addEventListener("click", () => {
        showConfirmModal(
            "Clear History",
            "Clear all history?",
            async () => {
                try {
                    const response = await fetch(
                        "/clear-generated-images/",
                        {
                            method: "POST",
                            headers: {
                                "X-CSRFToken": getCookie("csrftoken")
                            }
                        }
                    );

                    const result = await response.json();

                    if (!response.ok || !result.success) {
                        throw new Error(result.message || "Clear failed");
                    }

                    generatedImages = [];
                    displayHistory(generatedImages);

                } catch (error) {
                    console.error("Clear History Error:", error);
                    showSuccessModal("Error", "Unable to clear history.", "❌");
                }
            },
            "🗑️",
            "Clear All"
        );
    });
}

// Download
function downloadImage(url) {
    const link = document.createElement("a");
    link.href = url;
    link.download = "LumoraAI_Image.png";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Logout
if (logoutBtn) {
    logoutBtn.addEventListener("click", function (event) {
        event.preventDefault();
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

