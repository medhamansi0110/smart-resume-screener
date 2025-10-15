document.addEventListener('DOMContentLoaded', () => {
    // --- 1. Get references to all the HTML elements ---
    const form = document.getElementById('upload-form');
    const resultsContainer = document.getElementById('results-container');
    const loader = document.getElementById('loader');
    const submitBtn = document.getElementById('submit-btn');

    // --- 2. Fetch initial results when the page loads ---
    fetchResults();

    // --- 3. This is the main event listener for the form submission ---
    form.addEventListener('submit', async (e) => {
        // Prevent the browser from reloading the page
        e.preventDefault();

        // Show the loader and disable the button to prevent multiple clicks
        loader.classList.remove('hidden');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Screening...';

        // Create a FormData object from the form
        const formData = new FormData(form);

        try {
            // Send the data to the backend API
            const response = await fetch('/screen', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Screening request failed.');
            }
            
            // Clear the form fields and fetch the updated list of candidates
            form.reset();
            await fetchResults();

        } catch (error) {
            console.error('Error:', error);
            alert(`An error occurred: ${error.message}`);
        } finally {
            // Always hide the loader and re-enable the button
            loader.classList.add('hidden');
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fa-solid fa-magnifying-glass"></i> Screen Resume';
        }
    });

    // --- 4. Function to fetch all candidates from the backend ---
    async function fetchResults() {
        try {
            const response = await fetch('/results');
            const candidates = await response.json();
            displayResults(candidates);
        } catch (error) {
            console.error('Error fetching results:', error);
            resultsContainer.innerHTML = '<p class="placeholder">Could not load results.</p>';
        }
    }

    // --- 5. Function to display the candidates on the page (with new styling) ---
    function displayResults(candidates) {
        resultsContainer.innerHTML = ''; // Clear previous results

        if (candidates.length === 0) {
            resultsContainer.innerHTML = '<p class="placeholder">No candidates have been screened yet.</p>';
            return;
        }

        candidates.forEach(candidate => {
            const candidateCard = document.createElement('div');
            candidateCard.className = 'candidate';
            
            const skillsHTML = candidate.skills.map(skill => `<span>${skill}</span>`).join(' ');
            
            let scoreColor = '';
            if (candidate.score >= 8) {
                scoreColor = 'var(--success-color)';
            } else if (candidate.score >= 5) {
                scoreColor = 'var(--warning-color)';
            } else {
                scoreColor = 'var(--danger-color)';
            }

            candidateCard.innerHTML = `
                <div class="score-badge" style="background-color: ${scoreColor};">
                    <span class="score">${candidate.score}</span>
                    <span class="total">/ 10</span>
                </div>
                <div class="candidate-details">
                    <h3>${candidate.filename}</h3>
                    <p><strong>Justification:</strong> ${candidate.justification}</p>
                    <div class="candidate-skills">
                        ${skillsHTML || 'No matching skills found.'}
                    </div>
                </div>
            `;
            resultsContainer.appendChild(candidateCard);
        });
    }
});