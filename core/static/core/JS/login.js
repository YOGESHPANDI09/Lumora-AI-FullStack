const form = document.getElementById("loginForm");
const password = document.getElementById("password");
const showPassBtn = document.getElementById("ShowPassBtn");

showPassBtn.addEventListener("click", function () {

    if (password.type === "password") {

        password.type = "text";

        showPassBtn.innerHTML =
            '<i class="fa-solid fa-eye-slash"></i>';

    } else {

        password.type = "password";

        showPassBtn.innerHTML =
            '<i class="fa-solid fa-eye"></i>';

    }

});



// =======================================
// REAL EMAIL OTP
// =======================================

// FORGOT PASSWORD - SEND OTP
const forgotPassword = document.getElementById("forgotPassword");
const sendOtpBtn = document.getElementById("sendOtpBtn");
const verifyOtpBtn = document.getElementById("verifyOtpBtn");
const resetPasswordBtn = document.getElementById("resetPasswordBtn");
const resendOtpBtn = document.getElementById("resendOtpBtn");

// OTP COUNTDOWN TIMER
let otpInterval;
let remainingTime = 180;

function startOtpTimer() {
    clearInterval(otpInterval);

    remainingTime = 180;

    const timerDisplay = document.getElementById("timer");
    const otpTimer = document.getElementById("otpTimer");
    const verifyBtn = document.getElementById("verifyOtpBtn");

    otpTimer.style.display = "block";
    verifyBtn.disabled = false;
    resendOtpBtn.disabled = true;

    function updateTimer() {
        const minutes = Math.floor(remainingTime / 60);
        const seconds = remainingTime % 60;

        timerDisplay.textContent =
            String(minutes).padStart(2, "0") + ":" +
            String(seconds).padStart(2, "0");

        if (remainingTime <= 0) {
            clearInterval(otpInterval);
            verifyBtn.disabled = true;
            resendOtpBtn.disabled = false;
            return;
        }

        remainingTime--;
    }

    updateTimer();
    otpInterval = setInterval(updateTimer, 1000);
}

const csrfToken = document.querySelector(
    '[name=csrfmiddlewaretoken]'
).value;

forgotPassword.addEventListener("click", function (e) {
    e.preventDefault();

    document.getElementById("forgotBox").style.display = "block";
});


// SEND OTP
sendOtpBtn.addEventListener("click", async function () {
    const email = document.getElementById("resetEmail").value.trim();

    if (!email) {
        alert("Please enter your email address.");
        return;
    }

    try {
        const response = await fetch("/send-otp/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": csrfToken
            },
            body: new URLSearchParams({ email: email })
        });

        const data = await response.json();

        alert(data.message);

        if (data.success) {
            document.getElementById("otpSection").style.display = "block";
             document.getElementById("otpTimer").style.display = "flex";
             document.getElementById("newPasswordSection").style.display = "none";


    startOtpTimer();
        }

    } catch (error) {
        alert("Unable to connect to backend.");
        console.error(error);
    }
});


// VERIFY OTP
verifyOtpBtn.addEventListener("click", async function () {
    const email = document.getElementById("resetEmail").value.trim();
    const otp = document.getElementById("otpInput").value.trim();

    try {
        const response = await fetch("/verify-otp/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": csrfToken
            },
            body: new URLSearchParams({
                email: email,
                otp: otp
            })
        });

        const data = await response.json();

        alert(data.message);

        if (data.success) {
            document.getElementById("newPasswordSection").style.display = "block";
        }

    } catch (error) {
        alert("Unable to connect to backend.");
        console.error(error);
    }
});

// RESEND OTP
resendOtpBtn.addEventListener("click", async function () {

    const email = document.getElementById("resetEmail").value.trim();

    resendOtpBtn.disabled = true;
    resendOtpBtn.textContent = "Sending...";

    try {
        const response = await fetch("/send-otp/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": csrfToken
            },
            body: new URLSearchParams({ email: email })
        });

        const data = await response.json();

        if (data.success) {
            document.getElementById("otpInput").value = "";
            document.getElementById("newPasswordSection").style.display = "none";

            startOtpTimer();

            alert("A new OTP has been sent to your email.");
        } else {
            resendOtpBtn.disabled = false;
            alert(data.message);
        }

    } catch (error) {
        resendOtpBtn.disabled = false;
        alert("Unable to connect to backend.");
        console.error(error);

    } finally {
        resendOtpBtn.textContent = "Resend OTP";
    }
});


// RESET PASSWORD
resetPasswordBtn.addEventListener("click", async function () {
    const newPassword = document.getElementById("newPassword").value;

    if (!newPassword) {
        alert("Please enter your new password.");
        return;
    }

    try {
        const response = await fetch("/reset-password/", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": csrfToken
            },
            body: new URLSearchParams({
                new_password: newPassword
            })
        });

        const data = await response.json();

        alert(data.message);

        if (data.success) {
            window.location.href = "/login/";
        }

    } catch (error) {
        alert("Unable to connect to backend.");
        console.error(error);
    }
});