
async function sendMessage() {

    const input = document.getElementById("user-input");
    const chatBox = document.getElementById("chat-box");

    const message = input.value.trim();

    if (!message) return;

    const user = document.createElement("p");
    user.textContent = "You: " + message;
    chatBox.appendChild(user);

    input.value = "";

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        const bot = document.createElement("p");
        bot.textContent = "AI: " + data.response;

        chatBox.appendChild(bot);

    } catch (error) {

        const errorMessage = document.createElement("p");
        errorMessage.textContent = "Error: " + error.message;

        chatBox.appendChild(errorMessage);
    }
}
