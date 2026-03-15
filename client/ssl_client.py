import socket, ssl, json

SERVER_IP  = "CHANGE_TO_SERVER_IP"   # <- teammate changes this
ADMIN_PORT = 8443

def send_command(action, domain=None, ip=None):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode    = ssl.CERT_NONE

    try:
        with socket.create_connection((SERVER_IP, ADMIN_PORT)) as raw:
            with context.wrap_socket(raw) as ssock:
                cmd = {"action": action}
                if domain: cmd["domain"] = domain
                if ip:     cmd["ip"]     = ip

                ssock.send(json.dumps(cmd).encode())
                response = json.loads(ssock.recv(4096).decode())
                print(f"\n[ACTION]   {action.upper()}")
                print(f"[RESPONSE] {json.dumps(response, indent=2)}")
                print("-" * 40)
    except Exception as e:
        print(f"[SSL ERROR] {e}")

if __name__ == "__main__":
    print("=" * 40)
    print("  SSL ADMIN CLIENT - TEAMMATE 2")
    print("=" * 40)
    send_command("list")
    send_command("add", domain="newsite.local", ip="192.168.1.200")
    send_command("list")
    send_command("delete", domain="newsite.local")
    send_command("list")