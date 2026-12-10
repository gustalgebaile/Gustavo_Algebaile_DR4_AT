from http.server import HTTPServer, BaseHTTPRequestHandler


class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("Olá, turma! Conexão HTTP sem criptografia.".encode("utf-8"))


if __name__ == "__main__":
    HOST, PORTA = "0.0.0.0", 8080
    http_server = HTTPServer((HOST, PORTA), SimpleHTTPRequestHandler)
    print(f"Servidor HTTP rodando em http://{HOST}:{PORTA} ...")
    print("Pressione Ctrl+C para encerrar o servidor")
    try:
        http_server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando o servidor HTTP...")
    finally:
        http_server.server_close()