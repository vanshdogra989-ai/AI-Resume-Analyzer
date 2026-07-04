const form = document.getElementById("resume-form");
const submitBtn = document.getElementById("submit-btn");
const loadingEl = document.getElementById("loading");
const errorEl = document.getElementById("error");
const resultEl = document.getElementById("result");

// Show selected PDF name
const fileInput = document.getElementById("resume_file");
const uploadBox = document.querySelector(".upload-box");

fileInput.addEventListener("change", () => {
    if (fileInput.files.length > 0) {
        uploadBox.querySelector("h3").textContent = fileInput.files[0].name;
        uploadBox.querySelector("p").textContent = "PDF Selected ✔️";
        uploadBox.querySelector(".upload-icon").textContent = "✅";
    }
});

// Typewriter Effect
function typeWriter(element, text, speed = 12) {
    element.innerHTML = "";
    let i = 0;

    function typing() {
        if (i < text.length) {
            element.innerHTML += text.charAt(i);
            i++;
            setTimeout(typing, speed);
        }
    }

    typing();
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    errorEl.classList.add("hidden");
    resultEl.classList.add("hidden");
    loadingEl.classList.remove("hidden");

    submitBtn.disabled = true;
    submitBtn.innerHTML = "⏳ Analyzing...";

    const formData = new FormData(form);

    try {

        const response = await fetch("/analyze", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        loadingEl.classList.add("hidden");

        resultEl.classList.remove("hidden");
        resultEl.style.opacity = 0;

        setTimeout(() => {
            resultEl.style.transition = "0.6s";
            resultEl.style.opacity = 1;
            typeWriter(resultEl, data.analysis);
        }, 100);

    }

    catch (err) {

        loadingEl.classList.add("hidden");

        errorEl.textContent = "❌ " + err.message;
        errorEl.classList.remove("hidden");

    }

    finally {

        submitBtn.disabled = false;
        submitBtn.innerHTML = "✨ Analyze with AI";

    }

});

// Fade page on load
window.addEventListener("load", () => {
    document.body.style.opacity = 0;

    setTimeout(() => {
        document.body.style.transition = "opacity 0.8s";
        document.body.style.opacity = 1;
    }, 100);
});