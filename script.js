document.getElementById('aqi-form').addEventListener('submit', async function(e) {
    e.preventDefault();

    const submitBtn = document.getElementById('submit-btn');
    submitBtn.innerText = 'Calculating...';
    submitBtn.disabled = true;

    const payload = {
        temperature: document.getElementById('temperature').value,
        humidity: document.getElementById('humidity').value,
        wind_speed: document.getElementById('wind_speed').value,
        soil_moisture: document.getElementById('soil_moisture').value,
        month: document.getElementById('month').value,
        hour: document.getElementById('hour').value
    };

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (response.ok) {
            const resultCard = document.getElementById('result-card');
            resultCard.classList.remove('hidden');
            resultCard.style.borderLeftColor = data.color;

            const categoryPill = document.getElementById('aqi-category');
            categoryPill.innerText = data.category;
            categoryPill.style.backgroundColor = data.color;

            document.getElementById('aqi-value').innerText = data.aqi + " AQI";
            document.getElementById('aqi-advice').innerText = data.advice;
        } else {
            alert('Error: ' + data.error);
        }
    } catch (err) {
        alert('Could not reach backend server.');
    } finally {
        submitBtn.innerText = 'Calculate AQI';
        submitBtn.disabled = false;
    }
});