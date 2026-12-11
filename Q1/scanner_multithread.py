import socket
import subprocess
import ipaddress
import threading
import time

SUBREDE = "192.168.0.0/24"
PORTAS = [20, 21, 22, 23, 25, 56, 80, 110, 443]
TIMEOUT_PORTA = 0.5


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


def verificar_host(ip, resultados, lock):
    if host_ativo(ip):
        abertas = escanear_portas(ip)
        with lock:
            resultados.append((ip, abertas))


def main():
    rede = ipaddress.ip_network(SUBREDE, strict=False)
    threads = []
    resultados = []
    lock = threading.Lock()

    inicio = time.perf_counter()

    for ip_obj in rede.hosts():
        ip = str(ip_obj)
        thread = threading.Thread(target=verificar_host, args=(ip, resultados, lock))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    fim = time.perf_counter()

    for ip, abertas in resultados:
        print(f"Host ativo: {ip} | Portas abertas: {abertas}")

    print(f"\n[Multithread] Tempo total: {fim - inicio:.2f} segundos")


if __name__ == "__main__":
    main()