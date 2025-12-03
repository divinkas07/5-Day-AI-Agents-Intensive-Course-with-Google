document.getElementById('product-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = new FormData(e.target);
    const resultsSection = document.getElementById('results-section');
    const agentStatus = document.getElementById('agent-status');

    resultsSection.classList.remove('hidden');
    agentStatus.innerHTML = '<p>🚀 Agents are working...</p>';

    try {
        const description = formData.get('description');
        const tone = formData.get('tone');

        // 1. Call Copywriting Agent
        agentStatus.innerHTML += '<p>✍️ Generating copy...</p>';
        const copyResponse = await fetch('http://localhost:8000/copywriting/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ description, tone })
        });

        if (!copyResponse.ok) {
            throw new Error(`HTTP error! status: ${copyResponse.status}`);
        }

        const copyData = await copyResponse.json();

        document.getElementById('copy-result').innerHTML = `
            <p><strong>Facebook:</strong> ${copyData.facebook_text}</p>
            <p><strong>Instagram:</strong> ${copyData.instagram_text}</p>
            <p><strong>WhatsApp:</strong> ${copyData.whatsapp_text}</p>
        `;

        // 2. Call Vision/Search Agent (Mocking the flow for now as we might not have an image)
        // If image uploaded, we would send it to vision agent
        // If not, we might use search agent

        agentStatus.innerHTML += '<p>✅ Processing complete!</p>';

    } catch (error) {
        console.error('Error:', error);
        agentStatus.innerHTML += `<p style="color:red">❌ Error: ${error.message}</p>`;
    }
});
