import socket

SERVER_IP = "127.0.0.1"
SERVER_PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((SERVER_IP, SERVER_PORT))
    sock.listen(5)
    print(f"Servidor HTTP rodando em http://{SERVER_IP}:{SERVER_PORT}/")
    while True:
        with sock.accept()[0] as client:
            requisicao = client.recv(1024)
            print("Dados recebidos:\n", requisicao.decode("utf-8"))
            corpo = "<html><body><h1>Ola pessoal! Servidor HTTP funcionando!</h1></body></html>"
            resposta = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(corpo.encode('utf-8'))}\r\n"
                "Connection: close\r\n\r\n"
                f"{corpo}"
            )
            client.sendall(resposta.encode("utf-8"))