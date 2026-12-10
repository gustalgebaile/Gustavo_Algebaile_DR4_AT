import socket

HOST, PORTA = "10.2.12.2", 8080  # Substitua pelo IP da VM

with socket.create_connection((HOST, PORTA), timeout=10) as sock:
    requisicao = f"GET / HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n"
    sock.sendall(requisicao.encode("utf-8"))

    resposta = bytearray()
    while True:
        dados = sock.recv(4096)
        if not dados:
            break
        resposta.extend(dados)

    print("Resposta recebida do servidor (HTTP puro):")
    print(resposta.decode("utf-8", errors="ignore"))