console.log("MK Family JavaScript подключен!");

const userId = "web_" + Math.random().toString(36).slice(2);
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");


// Добавление сообщения в чат
function addMessage(text, sender) {

    const message = document.createElement("div");

    message.classList.add("message");

    if (sender === "user") {
        message.classList.add("user-message");
    } else {
        message.classList.add("bot-message");
    }

    const avatar = document.createElement("div");
    avatar.classList.add("avatar");
    avatar.textContent = sender === "user" ? "YOU" : "MK";

    const content = document.createElement("div");
    content.classList.add("message-content");

    const paragraph = document.createElement("p");
    paragraph.textContent = text;

    content.appendChild(paragraph);
    message.appendChild(avatar);
    message.appendChild(content);

    chatMessages.appendChild(message);

    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Отправка сообщения на Flask
async function sendMessage() {

    const text = messageInput.value.trim();

    if (text === "") {
        return;
    }

    addMessage(text, "user");

    messageInput.value = "";
    sendButton.disabled = true;

    try {

        const response = await fetch("/api/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: text,
                user_id: "userId"
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Ошибка сервера");
        }

        addMessage(data.response, "bot");

    } catch (error) {

        console.error("Ошибка:", error);

        addMessage(
            "Не удалось связаться с сервером. Попробуйте ещё раз.",
            "bot"
        );

    } finally {

        sendButton.disabled = false;
        messageInput.focus();

    }
}


// Отправка клавишей Enter
messageInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});