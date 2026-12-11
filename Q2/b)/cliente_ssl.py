import ssl, socket
from pathlib import Path

HOST, PORTA = "127.0.0.1", 4443
CAMINHO_CERT = Path(__file__).parent / "cert.pem"

def exibir_cifra(secure_sock):
    cifra_atual = secure_sock.cipher()
    print("\n--- Detalhes da Cifra ---")
    print(f"Cifra negociada: {cifra_atual[0]}")
    print(f"Versão do protocolo: {cifra_atual[1]}")
    print(f"Tamanho da chave (bits): {cifra_atual[2]}")

def exibir_certificado(secure_sock):
    cert = secure_sock.getpeercert()
    titular = dict(item[0] for item in cert.get("subject", ()))
    dominios_alt = [f"{tipo}: {valor}" for tipo, valor in cert.get("subjectAltName", ())]
    print("\n--- Detalhes do Certificado ---")
    print(f"Titular (Common Name): {titular.get('commonName')}")
    print(f"Válido até: {cert.get('notAfter')}")
    print(f"Domínios cobertos (SAN): {', '.join(dominios_alt)}")

if __name__ == "__main__":
    contexto = ssl.create_default_context(cafile=str(CAMINHO_CERT))
    with socket.create_connection((HOST, PORTA), timeout=10) as sock:
        with contexto.wrap_socket(sock, server_hostname=HOST) as secure_sock:
            print("Conexão segura estabelecida com sucesso!")
            exibir_cifra(secure_sock)
            exibir_certificado(secure_sock)

            requisicao = f"GET / HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n"
            secure_sock.sendall(requisicao.encode("utf-8"))

            resposta = bytearray()
            while True:
                dados = secure_sock.recv(4096)
                if not dados:
                    break
                resposta.extend(dados)
            print("\nResposta recebida do servidor:\n", resposta.decode("utf-8", errors="ignore"))