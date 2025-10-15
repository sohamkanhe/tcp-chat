from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
import socket
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app)

TCP_HOST = '127.0.0.1'
TCP_PORT = 12345

clients = {}

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('join')
def handle_join(data):
    sid = request.sid
    username = data['username']
    tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        tcp_socket.connect((TCP_HOST, TCP_PORT))
        tcp_socket.send(username.encode('utf-8'))
    except Exception as e:
        emit('status', {'message': f'Could not connect to the chat server: {e}'})
        return

    clients[sid] = {'tcp_socket': tcp_socket, 'username': username}
    threading.Thread(target=forward_to_web, args=(tcp_socket, sid)).start()

@socketio.on('message')
def handle_message(data):
    sid = request.sid
    client_data = clients.get(sid)
    if client_data:
        try:
            message = data['message']
            client_data['tcp_socket'].send(message.encode('utf-8'))
            emit('message', {'username': client_data['username'], 'message': message}, room=sid)
        except Exception as e:
            print(f"Error sending message to TCP server: {e}")

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    client_data = clients.pop(sid, None)
    if client_data:
        client_data['tcp_socket'].close()

def forward_to_web(tcp_socket, sid):
    while True:
        try:
            message = tcp_socket.recv(1024).decode('utf-8')
            if not message:
                break
            parts = message.split(':', 1)
            if len(parts) == 2:
                username, msg = parts
                socketio.emit('message', {'username': username.strip(), 'message': msg.strip()}, room=sid)
            else:
                socketio.emit('status', {'message': message}, room=sid)
        except Exception as e:
            print(f"Error forwarding to web: {e}")
            break
    if sid in clients:
        del clients[sid]

if __name__ == '__main__':
    socketio.run(app, debug=True, allow_unsafe_werkzeug=True)
