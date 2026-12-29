// Hero Cards Animation Loaded

console.log("Hero Animation Loaded 🚀");

const menuToggle = document.querySelector(".menu-toggle");
const navLinks = document.querySelector(".nav-links");



menuToggle.addEventListener("click", () => {
    console.log("Menu Clicked");
   
    navLinks.classList.toggle("active");
        console.log(navLinks.classList);
});

/* ===========================
        FAQ Accordion
=========================== */

const faqItems = document.querySelectorAll(".faq-item");

faqItems.forEach((item) => {

    const question = item.querySelector(".faq-question");

    question.addEventListener("click", () => {

        faqItems.forEach((faq) => {

            if(faq !== item){
                faq.classList.remove("active");
            }

        });

        item.classList.toggle("active");

    });

});

AOS.init({
    duration: 1000,
    once: true,
    offset: 100,
    easing: "ease-out-cubic"
});

/* ===========================
      Statistics Counter
=========================== */

const counters = document.querySelectorAll(".counter");

const startCounter = () => {
    counters.forEach(counter => {

        const target = parseFloat(counter.getAttribute("data-target"));
        let count = 0;

        const updateCounter = () => {

            const increment = target / 100;

            if (count < target) {

                count += increment;

                if (target % 1 !== 0) {
                    counter.innerText = count.toFixed(1);
                } else {
                    counter.innerText = Math.ceil(count);
                }

                requestAnimationFrame(updateCounter);

            } else {

                counter.innerText = target;

            }

        };

        updateCounter();

    });
};

const statsSection = document.querySelector(".stats");

const observer = new IntersectionObserver((entries) => {

    if (entries[0].isIntersecting) {

        startCounter();

        observer.unobserve(statsSection);

    }

}, { threshold: 0.5 });

observer.observe(statsSection);

/* ===========================
      Back To Top Button
=========================== */

const backToTop = document.getElementById("backToTop");

window.addEventListener("scroll", () => {

    if (window.scrollY > 300) {

        backToTop.style.display = "flex";

    } else {

        backToTop.style.display = "none";

    }

});

backToTop.addEventListener("click", () => {

    window.scrollTo({

        top: 0,

        behavior: "smooth"

    });

});

/* ===========================
        Loader
=========================== */

window.addEventListener("load", () => {

    const loader = document.getElementById("loader");

    setTimeout(() => {

        loader.classList.add("loader-hidden");

    }, 1000);

});

/* ===========================
        Premium AI Chat
=========================== */

document.addEventListener("DOMContentLoaded", () => {

    const chatToggle = document.getElementById("chatToggle");
    const chatBox = document.getElementById("chatBox");
    const closeChat = document.getElementById("closeChat");

    const sendBtn = document.getElementById("sendBtn");
    const userInput = document.getElementById("userInput");
    const chatMessages = document.getElementById("chatMessages");

    if (
        !chatToggle ||
        !chatBox ||
        !closeChat ||
        !sendBtn ||
        !userInput ||
        !chatMessages
    ) return;

    // Hide chat initially
    chatBox.style.display = "none";

    // Open Chat
    chatToggle.addEventListener("click", () => {
        chatBox.style.display = "flex";
    });

    // Close Chat
    closeChat.addEventListener("click", () => {
        chatBox.style.display = "none";
    });

    function sendMessage(){

        const message = userInput.value.trim();

        if(message === "") return;

        // User Message
        const userDiv = document.createElement("div");

        userDiv.className = "user-message";

        userDiv.textContent = message;

        chatMessages.appendChild(userDiv);

        userInput.value = "";

        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Bot Reply
        setTimeout(()=>{

            const botDiv = document.createElement("div");

            botDiv.className="bot-message";

            botDiv.textContent =
            "Thanks! This is a demo AI assistant. Real AI integration will be added soon.";

            chatMessages.appendChild(botDiv);

            chatMessages.scrollTop = chatMessages.scrollHeight;

        },800);

    }

    sendBtn.addEventListener("click",sendMessage);

    userInput.addEventListener("keypress",(e)=>{

        if(e.key==="Enter"){

            sendMessage();

        }

    });

});

/* ===========================
      Active Navigation
=========================== */

const navItems = document.querySelectorAll(".nav-links a");

navItems.forEach(link => {

    link.addEventListener("click", () => {

        navItems.forEach(item => item.classList.remove("active"));

        link.classList.add("active");

    });

});

// =======================================
// WATCH DEMO MODAL
// =======================================
// =======================================
// LUMORA AI - WATCH DEMO
// =======================================

const watchDemoBtn =
    document.getElementById("watchDemoBtn");

const demoModal =
    document.getElementById("demoModal");

const closeDemo =
    document.getElementById("closeDemo");

const demoVideo =
    document.getElementById("demoVideo");


// Open Demo
if (watchDemoBtn) {

    watchDemoBtn.addEventListener("click", function (e) {

        e.preventDefault();

        demoModal.style.display = "flex";

    });

}


// Close Demo
if (closeDemo) {

    closeDemo.addEventListener("click", function () {

        demoVideo.pause();

        demoVideo.currentTime = 0;

        demoModal.style.display = "none";

    });

}


// Close by clicking outside
if (demoModal) {

    demoModal.addEventListener("click", function (e) {

        if (e.target === demoModal) {

            demoVideo.pause();

            demoVideo.currentTime = 0;

            demoModal.style.display = "none";
            

        }

    });

}
/* ===========================
     Custom Coming Soon Modal
=========================== */

function showComingSoon(featureName) {
    const modal = document.getElementById("customAlertModal");
    const title = document.getElementById("customAlertTitle");
    const msg = document.getElementById("customAlertMsg");

    if (!modal) return;

    if (title) title.textContent = featureName;
    if (msg) msg.textContent = "This feature is coming soon! Stay tuned for updates.";

    modal.style.display = "flex";
}

function closeCustomAlert() {
    const modal = document.getElementById("customAlertModal");
    if (modal) modal.style.display = "none";
}

// Click outside modal to close
window.addEventListener("click", (e) => {
    const modal = document.getElementById("customAlertModal");
    if (e.target === modal) {
        modal.style.display = "none";
    }
});
