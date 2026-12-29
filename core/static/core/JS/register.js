// =======================================
// SHOW / HIDE PASSWORD
// =======================================

const passwordInput = document.getElementById("password");
const showPassBtn = document.getElementById("ShowPassBtn");

showPassBtn.addEventListener("click", function () {

    if (passwordInput.type === "password") {
        passwordInput.type = "text";
        this.innerHTML = '<i class="fa-solid fa-eye-slash"></i>';
    } else {
        passwordInput.type = "password";
        this.innerHTML = '<i class="fa-solid fa-eye"></i>';
    }

});


// =======================================
// SHOW / HIDE CONFIRM PASSWORD
// =======================================

const confirmPasswordInput = document.getElementById("confirmPassword");
const showConfirmPassBtn = document.getElementById("ShowConfirmPassBtn");

showConfirmPassBtn.addEventListener("click", function () {

    if (confirmPasswordInput.type === "password") {
        confirmPasswordInput.type = "text";
        this.innerHTML = '<i class="fa-solid fa-eye-slash"></i>';
    } else {
        confirmPasswordInput.type = "password";
        this.innerHTML = '<i class="fa-solid fa-eye"></i>';
    }

});