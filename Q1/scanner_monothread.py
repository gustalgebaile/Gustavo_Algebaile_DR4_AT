import socket
import subprocess
import ipaddress
import time

SUBREDE = "192.168.0.0/24"
PORTAS = [20, 21, 22, 23, 25, 56, 80, 110, 443]
TIMEOUT_PORTA = 0.5


def host_ativo(ip):
    # -c 1: envia 1 pacote ICMP | -W 1: aguarda no máximo 1 segundo pela resposta
    resultado = subprocess.run(
        ["ping", "-c", "1", "-W", "1", ip],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return resultado.returncode == 0


def escanear_portas(ip):
    portas_abertas = []
    for porta in PORTAS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(TIMEOUT_PORTA)
            if sock.connect_ex((ip, porta)) == 0:
                portas_abertas.append(porta)
    return portas_abertas


def main():
    rede = ipaddress.ip_network(SUBREDE, strict=False)
    inicio = time.perf_counter()

    for ip_obj in rede.hosts():
        ip = str(ip_obj)
        if host_ativo(ip):
            abertas = escanear_portas(ip)
            print(f"Host ativo: {ip} | Portas abertas: {abertas}")

    fim = time.perf_counter()
    print(f"\n[Monothread] Tempo total: {fim - inicio:.2f} segundos")


if __name__ == "__main__":
    main()