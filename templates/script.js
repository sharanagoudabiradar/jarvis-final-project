// script.js

document.addEventListener('DOMContentLoaded', () => {
    const activateButton = document.getElementById('activate-jarvis');
    const responseParagraph = document.getElementById('jarvis-response');
    const whatsappButton = document.getElementById('whatsapp-btn');
    const youtubeButton = document.getElementById('youtube-btn');

    // --- Core Activation Function ---
    activateButton.addEventListener('click', async () => {
        responseParagraph.textContent = 'Activating... please wait.';
        activateButton.disabled = true; // Disable button during activation

        try {
            // Send a POST request to the Flask backend endpoint
            const response = await fetch('/activate-jarvis', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json' // We are sending JSON data (even if it's empty)
                },
                // body: JSON.stringify({}) // No body needed for simple activation
            });

            // Check if the response was successful
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            // Parse the JSON response from Flask
            const data = await response.json();

            // Display the message from the backend
            responseParagraph.textContent = `Jarvis Response: ${data.message}`;
            responseParagraph.style.color = '#198754'; // Green success color

        } catch (error) {
            console.error('Error activating Jarvis:', error);
            responseParagraph.textContent = `Error: Could not connect to Jarvis. Check the console.`;
            responseParagraph.style.color = '#dc3545'; // Red error color
        } finally {
            activateButton.disabled = false; // Re-enable the button
        }
    });

    // --- Example for WhatsApp Button (using simple form data simulation) ---
    whatsappButton.addEventListener('click', async () => {
        const recipient = prompt("Enter recipient name (e.g., Shweta):");
        const message = prompt("Enter your message:");

        if (recipient && message) {
             try {
                const formData = new URLSearchParams();
                formData.append('recipient', recipient);
                formData.append('message', message);

                await fetch('/send-message', {
                    method: 'POST',
                    body: formData // Sends form-urlencoded data
                });

                alert(`Request to send message to ${recipient} queued.`);
            } catch (error) {
                console.error('Error sending message:', error);
                alert('Error sending message. Check the console.');
            }
        }
    });

    // --- Example for YouTube Button (using simple form data simulation) ---
    youtubeButton.addEventListener('click', async () => {
        const video = prompt("Enter a video title to play:");
        if (video) {
            try {
                const formData = new URLSearchParams();
                formData.append('video', video);

                await fetch('/play-youtube', {
                    method: 'POST',
                    body: formData
                });
                alert(`Request to play video: "${video}" sent.`);
            } catch (error) {
                console.error('Error playing video:', error);
                alert('Error playing video. Check the console.');
            }
        }
    });

});