import socket
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from dns_parser  import parse_dns_query, build_dns_response, build_nxdomain
from records     import resolve_local
from forwarder   import forward_to_upstream
from ssl_control import start_ssl_control

DNS_PORT = 5354

def handle_query(data, addr, sock):
    try:
        if len(data) < 12:
            print(f"[INVALID] Packet too short from {addr}")
            return

        txid, domain, qtype = parse_dns_query(data)

        if not domain or len(domain) > 253:
            print(f"[INVALID] Bad domain from {addr}")
            return

        print(f"\n[QUERY]   From {addr[0]}:{addr[1]} -> '{domain}'")

        ip = resolve_local(domain)

        if ip:
            print(f"[LOCAL]   {domain} -> {ip}")
            response = build_dns_response(txid, domain, ip)
        else:
            print(f"[FORWARD] {domain} -> asking 8.8.8.8")
            response = forward_to_upstream(data)
            if not response:
                print(f"[NXDOMAIN] Could not resolve {domain}")
                response = build_nxdomain(txid, domain)

        sock.sendto(response, addr)

    except Exception as e:
        print(f"[ERROR] {e}")

def start_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        sock.bind(("0.0.0.0", DNS_PORT))
    except OSError as e:
        print(f"[ERROR] Port {DNS_PORT} in use! Try another port.")
        sys.exit(1)

    print("=" * 45)
    print("   DNS SERVER STARTED")
    print(f"   UDP  port : {DNS_PORT}")
    print(f"   SSL  port : 8443")
    print(f"   Upstream  : 8.8.8.8")
    print("=" * 45)

    while True:
        try:
            data, addr = sock.recvfrom(512)
            t = threading.Thread(
                target=handle_query,
                args=(data, addr, sock)
            )
            t.daemon = True
            t.start()
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down...")
            break
        except Exception as e:
            print(f"[SERVER ERROR] {e}")

if __name__ == "__main__":
    ssl_thread = threading.Thread(target=start_ssl_control, daemon=True)
    ssl_thread.start()
    start_server()