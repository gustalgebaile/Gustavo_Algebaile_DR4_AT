import ipaddress
import os
import socket
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor

SUBREDE_PADRAO = "10.2.12.0/24"
TIMEOUT_SOCKET = 0.5
NUM_PROCESSOS = os.cpu_count() or 4

PORTAS = {
    20: "FTP-DATA",
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    56: "DNS",
    80: "HTTP",
    110: "POP",
    443: "HTTPS",
}


def ler_subrede():
    while True:
        entrada = input(
            f"Digite a sub-rede em notação CIDR [Enter para {SUBREDE_PADRAO}]: "
        ).strip() or SUBREDE_PADRAO
        try:
            return ipaddress.ip_network(entrada, strict=False)
        except ValueError:
            print("Sub-rede inválida. Tente novamente (ex: 192.168.15.0/24).")


def host_ativo(ip):
    resultado = subprocess.run(
        ["ping", "-c", "1", "-W", "1", ip],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return resultado.returncode == 0


def escanear_portas(ip):
    portas_abertas = []
    for porta, servico in PORTAS.items():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(TIMEOUT_SOCKET)
            if sock.connect_ex((ip, porta)) == 0:
                portas_abertas.append(f"{porta} ({servico})")
    return portas_abertas


def verificar_host(ip):
    if host_ativo(ip):
        return (ip, escanear_portas(ip))
    return None


def main():
    rede = ler_subrede()
    ips = [str(host) for host in rede.hosts()]

    inicio = time.perf_counter()

    with ProcessPoolExecutor(max_workers=NUM_PROCESSOS) as executor:
        resultados = list(executor.map(verificar_host, ips))

    fim = time.perf_counter()

    print(f"\n=== Port Scanner Multiprocessos ({rede}) ===")
    for item in resultados:
        if item is not None:
            ip, abertas = item
            portas_str = ", ".join(abertas) if abertas else "Nenhuma das portas monitoradas aberta"
            print(f"Host ativo: {ip} | Portas abertas: {portas_str}")

    print(f"Tempo total: {fim - inicio:.2f} segundos")


if __name__ == "__main__":
    main()