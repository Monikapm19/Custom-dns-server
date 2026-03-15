import socket, struct, threading, time, statistics

SERVER_IP   = "CHANGE_TO_SERVER_IP"   # <- teammate changes this
SERVER_PORT = 5354
results     = []
lock        = threading.Lock()

def build_query(domain):
    txid   = 0x1234
    header = struct.pack("!HHHHHH", txid, 0x0100, 1, 0, 0, 0)
    q      = b""
    for part in domain.split("."):
        q += bytes([len(part)]) + part.encode()
    q += b'\x00' + struct.pack("!HH", 1, 1)
    return header + q

def single_query(domain):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(2)
    start = time.time()
    try:
        s.sendto(build_query(domain), (SERVER_IP, SERVER_PORT))
        s.recvfrom(512)
        latency = (time.time() - start) * 1000
        with lock:
            results.append(latency)
    except:
        pass
    finally:
        s.close()

def run_test(num_clients, domain="example.local"):
    global results
    results = []
    threads = [
        threading.Thread(target=single_query, args=(domain,))
        for _ in range(num_clients)
    ]
    start = time.time()
    for t in threads: t.start()
    for t in threads: t.join()
    elapsed = time.time() - start

    if results:
        print(f"\n{'='*45}")
        print(f"  Clients    : {num_clients}")
        print(f"  Successful : {len(results)}/{num_clients}")
        print(f"  Total time : {elapsed:.3f}s")
        print(f"  Avg latency: {statistics.mean(results):.2f}ms")
        print(f"  Min latency: {min(results):.2f}ms")
        print(f"  Max latency: {max(results):.2f}ms")
        print(f"  Throughput : {len(results)/elapsed:.1f} q/s")
        print(f"{'='*45}")

if __name__ == "__main__":
    print("=" * 45)
    print("  PERFORMANCE TEST - TEAMMATE 3")
    print("=" * 45)
    for n in [10, 50, 100, 200]:
        run_test(n)