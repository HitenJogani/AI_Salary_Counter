document.getElementById('uploadForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const fileInput = document.getElementById('resumeInput');
    const submitBtn = document.getElementById('submitBtn');
    const loadingText = document.getElementById('loading');
    const resultContainer = document.getElementById('resultContainer');
    const resultText = document.getElementById('resultText');

    const formData = new FormData();
    formData.append('resume', fileInput.files[0]);

    // UI Updates
    submitBtn.disabled = true;
    loadingText.classList.remove('hidden');
    resultContainer.classList.add('hidden');

    try {
        const response = await fetch('http://127.0.0.1:5000/analyze-resume', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.status === "success") {
            resultText.style.color = "#333";
            resultText.innerText = data.data;
        } else if (data.status === "rejected") {
            resultText.style.color = "red";
            resultText.innerText = "❌ " + data.message;
        } else {
            resultText.style.color = "red";
            resultText.innerText = "Error: " + data.error;
        }
    } catch (error) {
        resultText.style.color = "red";
        resultText.innerText = "Connection failed. Please make sure the backend is running.";
    }

    // UI Revert
    submitBtn.disabled = false;
    loadingText.classList.add('hidden');
    resultContainer.classList.remove('hidden');
});