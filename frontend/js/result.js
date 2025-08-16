const resultOutput = document.getElementById('prediction-output');
const loader = document.getElementById('loader');
const errorMessage = document.getElementById('error-message');

function showLoader() {
    loader.style.display = 'block';
    resultOutput.style.display = 'none';
    errorMessage.style.display = 'none';
}

function hideLoader() {
    loader.style.display = 'none';
}

function displayPrediction(data) {
    hideLoader();
    resultOutput.style.display = 'block';
    errorMessage.style.display = 'none';

    const { severity, confidence, explanation } = data;
    const confidencePercent = (confidence * 100).toFixed(2);

    // Sanitize severity to be used as a CSS class
    const severityClass = `severity-${severity.replace(/\s+/g, '-')}`;

    resultOutput.innerHTML = `
        <div class="severity-card ${severityClass}">
            <h3>${severity}</h3>
            <p><strong>Confidence:</strong> ${confidencePercent}%</p>
        </div>
        <p style="margin-top: 1rem;"><strong>Explanation:</strong> ${explanation}</p>
    `;
}

function displayError(message) {
    hideLoader();
    resultOutput.style.display = 'none';
    errorMessage.style.display = 'block';
    errorMessage.textContent = message;
}

function clearResult() {
    resultOutput.style.display = 'none';
    errorMessage.style.display = 'none';
    resultOutput.innerHTML = '';
    errorMessage.innerHTML = '';
}
