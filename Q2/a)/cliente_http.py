import socket

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.connect((SERVER_IP, SERVER_PORT))
    requisicao = f"GET / HTTP/1.1\r\nHost: {SERVER_IP}\r\nConnection: close\r\n\r\n"
    sock.sendall(requisicao.encode("utf-8"))
    reply = sock.recv(4096)
    print("Resposta do servidor:\n", reply.decode("utf-8"))