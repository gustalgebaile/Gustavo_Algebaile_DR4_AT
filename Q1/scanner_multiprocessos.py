import socket
import subprocess
import ipaddress
import time
from concurrent.futures import ProcessPoolExecutor

SUBREDE = "192.168.0.0/24"
PORTAS = [20, 21, 22, 23, 25, 56, 80, 110, 443]
TIMEOUT_PORTA = 0.5
NUM_PROCESSOS = 6
def host_ativo(ip):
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

def verificar_host(ip):
    if host_ativo(ip):
        return (ip, escanear_portas(ip))
    return None

def main():
    rede = ipaddress.ip_network(SUBREDE, strict=False)
    lista_ips = [str(ip_obj) for ip_obj in rede.hosts()]

    inicio = time.perf_counter()

    with ProcessPoolExecutor(max_workers=NUM_PROCESSOS) as executor:
        resultados = list(executor.map(verificar_host, lista_ips))

    fim = time.perf_counter()

    for item in resultados:
        if item is not None:
            ip, abertas = item
            print(f"Host ativo: {ip} | Portas abertas: {abertas}")

    print(f"\n[Multiprocessos] Tempo total: {fim - inicio:.2f} segundos")

if __name__ == "__main__":
    main()