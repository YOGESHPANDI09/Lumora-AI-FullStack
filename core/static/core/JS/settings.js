// =======================================
// LUMORA AI - SETTINGS JAVASCRIPT
// =======================================

// Logout Confirmation (Dark-Neon Modal)
const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {
    logoutBtn.addEventListener("click", function (event) {
        event.preventDefault();

        const logoutUrl = logoutBtn.getAttribute("href") || "/logout/";

        showConfirmModal(
            "Logout",
            "Are you sure you want to logout?",
            () => {
                window.location.href = logoutUrl;
            },
            "🚪",
            "Logout"
        );
    });
}

// Delete Account Confirmation (Dark-Neon Modal)
function confirmDeleteAccount() {
    showConfirmModal(
        "Delete Account",
        "Are you sure you want to permanently delete your account?",
        () => {
            const form = document.getElementById("deleteAccountForm");
            if (form) {
                form.submit();
            }
        },
        "🗑️",
        "Delete"
    );
}
