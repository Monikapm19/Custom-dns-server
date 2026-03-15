import socket, struct

SERVER_IP   = "CHANGE_TO_SERVER_IP"   # <- teammate changes this
SERVER_PORT = 5354

def build_query(domain):
    txid   = 0xAAAA
    header = struct.pack("!HHHHHH", txid, 0x0100, 1, 0, 0, 0)
    q      = b""
    for part in domain.split("."):
        q += bytes([len(part)]) + part.encode()
    q += b'\x00' + struct.pack("!HH", 1, 1)
    return header + q

def parse_ip(data):
    try:
        if len(data) > 28:
            return ".".join(str(b) for b in data[-4:])
        return "No IP found"
    except:
        return "Parse error"

def query_dns(domain):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(3)
    try:
        print(f"[CLIENT] Querying -> {domain}")
        sock.sendto(build_query(domain), (SERVER_IP, SERVER_PORT))
        data, _ = sock.recvfrom(512)
        ip = parse_ip(data)
        print(f"[RESULT] {domain} -> {ip}")
        print("-" * 40)
    except socket.timeout:
        print(f"[TIMEOUT] No response for {domain}")
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    print("=" * 40)
    print("  DNS CLIENT - TEAMMATE 1")
    print("=" * 40)
    query_dns("example.local")
    query_dns("mail.local")
    query_dns("web.local")
    query_dns("api.local")
    query_dns("db.local")