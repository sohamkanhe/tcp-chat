document.addEventListener('DOMContentLoaded', () => {
    const socket = io();

    const messages = document.getElementById('messages');
    const messageInput = document.getElementById('message-input');
    const sendButton = document.getElementById('send-button');

    let username = prompt("Please enter your username:");
    if (!username) {
        username = "Anonymous";
    }

    socket.emit('join', { username });

    sendButton.addEventListener('click', () => {
        const message = messageInput.value;
        if (message) {
            socket.emit('message', { message });
            messageInput.value = '';
        }
    });

    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendButton.click();
        }
    });

    socket.on('message', (data) => {
        const messageElement = document.createElement('div');
        messageElement.classList.add('message');

        if (data.username === username) {
            messageElement.classList.add('sent');
        } else {
            messageElement.classList.add('received');
        }

        const bubbleElement = document.createElement('div');
        bubbleElement.classList.add('bubble');

        const usernameElement = document.createElement('div');
        usernameElement.classList.add('username');
        usernameElement.textContent = data.username;

        const contentElement = document.createElement('div');
        contentElement.classList.add('content');
        contentElement.textContent = data.message;

        bubbleElement.appendChild(usernameElement);
        bubbleElement.appendChild(contentElement);
        messageElement.appendChild(bubbleElement);
        messages.appendChild(messageElement);
        messages.scrollTop = messages.scrollHeight;
    });

    socket.on('status', (data) => {
        const statusElement = document.createElement('div');
        statusElement.classList.add('status');
        statusElement.textContent = data.message;
        messages.appendChild(statusElement);
        messages.scrollTop = messages.scrollHeight;
    });
});
