// Weather Agent - Flask UI JavaScript

// Mode switching
document.querySelectorAll('.mode-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const mode = btn.dataset.mode;

        // Update button states
        document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        // Update content visibility
        document.querySelectorAll('.mode-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${mode}-mode`).classList.add('active');
    });
});

// Single location form submission
document.getElementById('single-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const location = document.getElementById('location').value;
    const llmProvider = document.getElementById('llm-provider').value;
    const units = document.getElementById('units').value;

    showLoading();
    hideError();
    hideResults();

    try {
        const response = await fetch('/api/analyze-single', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                location,
                llm_provider: llmProvider,
                units
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to analyze weather');
        }

        displayResults(data);
    } catch (error) {
        showError(error.message);
    } finally {
        hideLoading();
    }
});

// Itinerary form submission
document.getElementById('itinerary-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const dates = Array.from(document.querySelectorAll('input[name="date[]"]')).map(input => input.value);
    const locations = Array.from(document.querySelectorAll('input[name="location[]"]')).map(input => input.value);
    const llmProvider = document.getElementById('itinerary-llm').value;
    const units = document.getElementById('itinerary-units').value;

    const itinerary = dates.map((date, index) => ({
        date,
        location: locations[index]
    }));

    showLoading();
    hideError();
    hideResults();

    try {
        const response = await fetch('/api/analyze-itinerary', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                itinerary,
                llm_provider: llmProvider,
                units
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Failed to analyze itinerary');
        }

        displayResults(data);
    } catch (error) {
        showError(error.message);
    } finally {
        hideLoading();
    }
});

// Add itinerary item
function addItineraryItem() {
    const container = document.getElementById('itinerary-items');
    const item = document.createElement('div');
    item.className = 'itinerary-item';
    item.innerHTML = `
        <div class="form-row">
            <div class="form-group">
                <label>Date</label>
                <input type="date" name="date[]" required>
            </div>
            <div class="form-group">
                <label>Location</label>
                <input type="text" name="location[]" placeholder="e.g., Tokyo, Japan" required>
            </div>
            <button type="button" class="btn-remove" onclick="removeItineraryItem(this)">✕</button>
        </div>
    `;
    container.appendChild(item);
}

// Remove itinerary item
function removeItineraryItem(button) {
    const items = document.querySelectorAll('.itinerary-item');
    if (items.length > 1) {
        button.closest('.itinerary-item').remove();
    }
}

// Show loading
function showLoading() {
    document.getElementById('loading').style.display = 'block';
}

// Hide loading
function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

// Show error
function showError(message) {
    document.getElementById('error-message').textContent = message;
    document.getElementById('error').style.display = 'block';
}

// Hide error
function hideError() {
    document.getElementById('error').style.display = 'none';
}

// Clear error
function clearError() {
    hideError();
}

// Show results
function showResults() {
    document.getElementById('results').style.display = 'block';
}

// Hide results
function hideResults() {
    document.getElementById('results').style.display = 'none';
}

// Clear results
function clearResults() {
    hideResults();
    document.getElementById('results-content').innerHTML = '';
}

// Display results
function displayResults(data) {
    const content = document.getElementById('results-content');

    // Convert markdown-style formatting to HTML
    const formattedAnalysis = formatAnalysis(data.analysis);

    let html = '';

    if (data.location) {
        html += `<div style="background: #f1f5f9; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <strong>📍 Location:</strong> ${data.location}<br>
            <strong>🔍 Travel Advisory:</strong> ${data.travel_advisory_enabled ? 'Enabled' : 'Disabled'}
        </div>`;
    } else if (data.itinerary) {
        html += `<div style="background: #f1f5f9; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
            <strong>📍 Itinerary:</strong> ${data.itinerary.length} locations<br>
            <strong>🔍 Travel Advisory:</strong> ${data.travel_advisory_enabled ? 'Enabled' : 'Disabled'}
        </div>`;
    }

    html += formattedAnalysis;

    content.innerHTML = html;
    showResults();

    // Scroll to results
    document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// Format analysis text
function formatAnalysis(text) {
    // Convert markdown-style headers to HTML
    text = text.replace(/^## (.+)$/gm, '<h2>$1</h2>');
    text = text.replace(/^### (.+)$/gm, '<h3>$1</h3>');

    // Convert bold
    text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');

    // Convert lists
    text = text.replace(/^\* (.+)$/gm, '<li>$1</li>');
    text = text.replace(/^- (.+)$/gm, '<li>$1</li>');
    text = text.replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>');

    // Convert line breaks
    text = text.replace(/\n\n/g, '</p><p>');
    text = '<p>' + text + '</p>';

    return text;
}

// Set minimum date to today for itinerary
document.querySelectorAll('input[type="date"]').forEach(input => {
    const today = new Date().toISOString().split('T')[0];
    input.min = today;
});
