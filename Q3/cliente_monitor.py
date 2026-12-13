# Cliente TCP de monitoramento com menu e JSON
import socket, json
from struct import pack, unpack

SERVIDOR = ("127.0.0.1", 9500)

def enviar_json(sock, dados):
    payload = json.dumps(dados, ensure_ascii=False).encode("utf-8")
    frame = pack("!I", len(payload)) + payload
    sock.sendall(frame)

def receber_json(sock):
    cabecalho = sock.recv(4)
    if not cabecalho:
        return None
    tamanho = unpack("!I", cabecalho)[0]
    buffer = bytearray()
    while len(buffer) < tamanho:
        pedaco = sock.recv(tamanho - len(buffer))
        if not pedaco:
            return None
        buffer.extend(pedaco)
    return json.loads(buffer.decode("utf-8"))

def exibir_menu():
    print("\n--- Menu de Monitoramento ---")
    print("1. CPUs")
    print("2. Memória RAM e virtual")
    print("3. Discos")
    print("4. Processos")
    print("5. Processos Top 5 CPU")
    print("6. Redes")
    print("7. Sistema (Boot, Uptime e Usuários)")
    print("8. Sair")

def exibir_resposta(resp):
    if resp["status"] != "ok":
        print("\nServidor:", resp["mensagem"])
        return

    dados = resp["dados"]
    # Para a lista completa de processos, mostra resumido em colunas
    if "processos" in dados:
        print(f"\nTotal de processos: {dados['total']}")
        for p in dados["processos"][:25]:
            print(f"PID: {p['pid']:<6} | {p['usuario']:<12} | {p['status']:<10} | Mem: {p['mem_%']}% | {p['nome']}")
        if dados["total"] > 25:
            print(f"... (exibindo 25 de {dados['total']} processos)")
    else:
        print("\nResposta do servidor:")
        print(json.dumps(dados, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            client.settimeout(10.0)
            client.connect(SERVIDOR)
            print(f"Conectado ao servidor {SERVIDOR[0]}:{SERVIDOR[1]}")
            while True:
                exibir_menu()
                opcao = input("Escolha uma opção: ").strip()
                enviar_json(client, {"opcao": opcao})
                resp = receber_json(client)
                if resp is None:
                    print("Conexão encerrada pelo servidor.")
                    break
                exibir_resposta(resp)
                if resp["status"] == "sair":
                    break
    except ConnectionRefusedError:
        print("Erro: Conexão recusada. Verifique se o servidor está rodando.")
    except socket.timeout:
        print("Erro: Timeout na resposta do servidor.")
    except KeyboardInterrupt:
        print("\nCliente encerrado.")
    except Exception as ex:
        print("Erro:", ex)