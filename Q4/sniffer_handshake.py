from scapy.all import sniff, IP, TCP

INTERFACE = "lo"
PORTA_SERVIDOR = 9500

mss_cliente = None
mss_servidor = None
etapa = 0

def extrair_mss(tcp):
    for opcao, valor in tcp.options:
        if opcao == "MSS":
            return valor
    return None

def analisar_pacote(pkt):
    global mss_cliente, mss_servidor, etapa

    if not (pkt.haslayer(IP) and pkt.haslayer(TCP)):
        return

    ip = pkt[IP]
    tcp = pkt[TCP]
    flags = str(tcp.flags)

    # 1º passo: Cliente -> Servidor (SYN)
    if flags == "S" and tcp.dport == PORTA_SERVIDOR and etapa == 0:
        etapa = 1
        mss_cliente = extrair_mss(tcp)
        print("\n[1/3] SYN (Cliente -> Servidor)")
        print(f"      {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"      Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Window: {tcp.window} | MSS: {mss_cliente} bytes")

    # 2º passo: Servidor -> Cliente (SYN, ACK)
    elif flags == "SA" and tcp.sport == PORTA_SERVIDOR and etapa == 1:
        etapa = 2
        mss_servidor = extrair_mss(tcp)
        print("\n[2/3] SYN-ACK (Servidor -> Cliente)")
        print(f"      {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"      Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Window: {tcp.window} | MSS: {mss_servidor} bytes")

    # 3º passo: Cliente -> Servidor (ACK)
    elif flags == "A" and tcp.dport == PORTA_SERVIDOR and etapa == 2 and len(tcp.payload) == 0:
        etapa = 3
        print("\n[3/3] ACK (Cliente -> Servidor)")
        print(f"      {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
        print(f"      Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Window: {tcp.window}")
        print("\n--- Conexão TCP estabelecida (Three-Way Handshake concluído) ---")
        if mss_cliente and mss_servidor:
            mss_negociado = min(mss_cliente, mss_servidor)
            print(f"MSS anunciado pelo cliente:  {mss_cliente} bytes")
            print(f"MSS anunciado pelo servidor: {mss_servidor} bytes")
            print(f"MSS efetivo para troca de dados: {mss_negociado} bytes")

if __name__ == "__main__":
    print(f"Aguardando handshake TCP na interface '{INTERFACE}' (porta {PORTA_SERVIDOR})...")
    sniff(
        iface=INTERFACE,
        filter=f"tcp port {PORTA_SERVIDOR}",
        prn=analisar_pacote,
        stop_filter=lambda _: etapa == 3,
        timeout=30
    )
    print("Captura finalizada.")