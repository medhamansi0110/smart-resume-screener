document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('upload-form');
    const resultsContainer = document.getElementById('results-container');
    const loader = document.getElementById('loader');
    const submitBtn = document.getElementById('submit-btn');

    fetchResults();

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        loader.classList.remove('hidden');
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Screening...';

        const formData = new FormData(form);

        try {
            const response = await fetch('/screen', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Screening request failed.');
            }
            
            form.reset();
            await fetchResults();

        } catch (error) {
            console.error('Error:', error);
            alert(`An error occurred: ${error.message}`);
        } finally {
            loader.classList.add('hidden');
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fa-solid fa-magnifying-glass"></i> Screen Resume';
        }
    });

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

    function displayResults(candidates) {
        resultsContainer.innerHTML = ''; 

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