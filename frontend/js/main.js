document.addEventListener('DOMContentLoaded', () => {
    const predictionForm = document.getElementById('prediction-form');
    const resetButton = document.getElementById('reset-btn');

    // The backend API endpoint
    const API_URL = 'https://traffic-accident-env.eba-5jqu9da2.us-west-2.elasticbeanstalk.com/predict';

    if (predictionForm) {
        predictionForm.addEventListener('submit', async (event) => {
            event.preventDefault(); // Prevent the default form submission

            // 1. Clear previous results and show loader
            clearResult();
            showLoader();

            // 2. Get form data
            const formData = getFormData();

            if (!formData) {
                // If form data is invalid, stop and hide loader
                hideLoader();
                displayError("Please fill out all required fields correctly.");
                return;
            }

            // 3. Send data to the backend
            try {
                const response = await fetch(API_URL, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.detail || `HTTP error! Status: ${response.status}`);
                }

                const resultData = await response.json();
                
                // 4. Display the prediction
                displayPrediction(resultData);

            } catch (error) {
                console.error('Error fetching prediction:', error);
                // 5. Display an error message
                displayError(`Failed to get prediction. ${error.message}. Is the backend server running?`);
            }
        });
    }

    if (resetButton) {
        resetButton.addEventListener('click', () => {
            resetForm();
        });
    }
});
