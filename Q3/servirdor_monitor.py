# Servidor TCP de monitoramento com psutil e JSON
import socket, json, time, datetime, psutil
from struct import pack, unpack

HOST = "127.0.0.1"
PORTA = 9500

def enviar_json(conn, dados):
    payload = json.dumps(dados, ensure_ascii=False).encode("utf-8")
    # Envia o tamanho nos 4 primeiros bytes (!I) + corpo em JSON
    frame = pack("!I", len(payload)) + payload
    conn.sendall(frame)

def receber_json(conn):
    cabecalho = conn.recv(4)
    if not cabecalho:
        return None
    tamanho = unpack("!I", cabecalho)[0]
    buffer = bytearray()
    while len(buffer) < tamanho:
        pedaco = conn.recv(tamanho - len(buffer))
        if not pedaco:
            return None
        buffer.extend(pedaco)
    return json.loads(buffer.decode("utf-8"))

def para_gb(valor):
    return round(valor / (1024 ** 3), 2)

def obter_cpus():
    freq = psutil.cpu_freq()
    return {
        "nucleos_fisicos": psutil.cpu_count(logical=False),
        "nucleos_logicos": psutil.cpu_count(logical=True),
        "uso_total_%": psutil.cpu_percent(interval=0.5),
        "uso_por_nucleo_%": psutil.cpu_percent(interval=0.1, percpu=True),
        "frequencia_mhz": round(freq.current, 1) if freq else "N/A"
    }

def obter_memoria():
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "ram": {
            "total_gb": para_gb(ram.total),
            "usada_gb": para_gb(ram.used),
            "disponivel_gb": para_gb(ram.available),
            "uso_%": ram.percent
        },
        "swap": {
            "total_gb": para_gb(swap.total),
            "usada_gb": para_gb(swap.used),
            "livre_gb": para_gb(swap.free),
            "uso_%": swap.percent
        }
    }

def obter_discos():
    particoes = []
    for p in psutil.disk_partitions(all=False):
        if p.fstype == "squashfs":
            continue
        try:
            uso = psutil.disk_usage(p.mountpoint)
            particoes.append({
                "dispositivo": p.device,
                "montagem": p.mountpoint,
                "tipo": p.fstype,
                "total_gb": para_gb(uso.total),
                "usado_gb": para_gb(uso.used),
                "livre_gb": para_gb(uso.free),
                "uso_%": uso.percent
            })
        except PermissionError:
            continue
    return {"particoes": particoes}

def obter_processos():
    lista = []
    for proc in psutil.process_iter(["pid", "name", "username", "status", "memory_percent"]):
        try:
            info = proc.info
            lista.append({
                "pid": info["pid"],
                "nome": info["name"],
                "usuario": info["username"] or "N/A",
                "status": info["status"],
                "mem_%": round(info["memory_percent"] or 0.0, 2)
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return {"total": len(lista), "processos": lista}

def obter_top5_cpu():
    procs = []
    for proc in psutil.process_iter(["pid", "name", "username"]):
        try:
            proc.cpu_percent(interval=None)
            procs.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    time.sleep(0.5)

    medicoes = []
    for proc in procs:
        try:
            medicoes.append({
                "pid": proc.pid,
                "nome": proc.name(),
                "usuario": proc.username(),
                "cpu_%": round(proc.cpu_percent(interval=None), 2),
                "mem_%": round(proc.memory_percent(), 2)
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    top5 = sorted(medicoes, key=lambda x: x["cpu_%"], reverse=True)[:5]
    return {"top5_cpu": top5}

def obter_redes():
    enderecos = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    io = psutil.net_io_counters()
    interfaces = []
    for nome, addrs in enderecos.items():
        ipv4 = next((a.address for a in addrs if a.family == socket.AF_INET), "N/A")
        mac = next((a.address for a in addrs if a.family == psutil.AF_LINK), "N/A")
        ativa = stats[nome].isup if nome in stats else False
        interfaces.append({"interface": nome, "ativa": ativa, "ipv4": ipv4, "mac": mac})
    return {
        "interfaces": interfaces,
        "enviado_mb": round(io.bytes_sent / (1024 ** 2), 2),
        "recebido_mb": round(io.bytes_recv / (1024 ** 2), 2),
        "pacotes_enviados": io.packets_sent,
        "pacotes_recebidos": io.packets_recv
    }

def obter_sistema():
    boot = datetime.datetime.fromtimestamp(psutil.boot_time())
    uptime = str(datetime.datetime.now() - boot).split(".")[0]
    usuarios = [
        {"usuario": u.name, "terminal": u.terminal or "N/A", "host": u.host or "local"}
        for u in psutil.users()
    ]
    return {
        "hostname": socket.gethostname(),
        "boot": boot.strftime("%d/%m/%Y %H:%M:%S"),
        "uptime": uptime,
        "usuarios": usuarios
    }

def processar_opcao(opcao):
    match opcao:
        case "1":
            return {"status": "ok", "dados": obter_cpus()}
        case "2":
            return {"status": "ok", "dados": obter_memoria()}
        case "3":
            return {"status": "ok", "dados": obter_discos()}
        case "4":
            return {"status": "ok", "dados": obter_processos()}
        case "5":
            return {"status": "ok", "dados": obter_top5_cpu()}
        case "6":
            return {"status": "ok", "dados": obter_redes()}
        case "7":
            return {"status": "ok", "dados": obter_sistema()}
        case "8":
            return {"status": "sair", "mensagem": "Conexão encerrada."}
        case _:
            return {"status": "erro", "mensagem": "Opção inválida."}

if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PORTA))
        srv.listen(5)
        print(f"Servidor ativo em {HOST}:{PORTA}...")
        try:
            while True:
                conn, addr = srv.accept()
                print(f"Conectado com {addr}")
                with conn:
                    while True:
                        req = receber_json(conn)
                        if req is None:
                            break
                        opcao = str(req.get("opcao", "")).strip()
                        resp = processar_opcao(opcao)
                        enviar_json(conn, resp)
                        if resp["status"] == "sair":
                            break
                print(f"Cliente {addr} desconectado.")
        except KeyboardInterrupt:
            print("\nServidor encerrado.")