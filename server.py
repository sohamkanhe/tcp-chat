
import socket
import threading

HOST = '127.0.0.1'
PORT = 12345
clients = {}

def handle_client(client_socket):
    try:
        username = client_socket.recv(1024).decode('utf-8')
        if not username:
            client_socket.close()
            return
        clients[client_socket] = username
        broadcast(f"{username} has joined the chat!", client_socket)
        print(f"[*] {username} has joined the chat.")
    except:
        client_socket.close()
        return

    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            if not message:
                break
            username = clients.get(client_socket, "Unknown")
            print(f"Received message from {username}: {message}")
            broadcast(f"{username}: {message}", client_socket)
        except:
            break

    if client_socket in clients:
        username = clients[client_socket]
        del clients[client_socket]
        broadcast(f"{username} has left the chat.", None)
        print(f"[*] {username} has left the chat.")
    client_socket.close()

def broadcast(message, sender_socket):
    for client_socket in list(clients.keys()):
        if client_socket != sender_socket:
            try:
                client_socket.send(message.encode('utf-8'))
            except:
                if client_socket in clients:
                    del clients[client_socket]
                    client_socket.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"[*] Listening on {HOST}:{PORT}")

    while True:
        client_socket, addr = server.accept()
        print(f"[*] Accepted connection from {addr[0]}:{addr[1]}")
        client_handler = threading.Thread(target=handle_client, args=(client_socket,))
        client_handler.start()

if __name__ == "__main__":
    main()
