import socket
import sys
import re
import time


def parse_args():
    if len(sys.argv) != 3:
        print("Usage: python guess_client.py <server_ip> <port>")
        sys.exit(1)
    host = sys.argv[1]
    try:
        port = int(sys.argv[2])
    except ValueError:
        print("Port must be an integer.")
        sys.exit(1)
    return host, port


def run_client(host, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    sock.connect((host, port))
    print(f"[BOT] Connected to {host}:{port}")

    low, high, current_guess = 1, None, None
    guess_count = 0
    start_time = time.perf_counter()

    try:
        buffer = b""
        while True:
            data = sock.recv(4096)
            if not data:
                print("[BOT] Server closed the connection.")
                break

            chunk = data.decode("utf-8", errors="replace")
            print(chunk, end="", flush=True)
            buffer += data
            text = buffer.decode("utf-8", errors="replace")

            if high is None:
                match = re.search(r"between 1 and (\d+)", text)
                if match:
                    high = int(match.group(1))
                    print(f"[BOT] Range detected: 1 to {high}")

            if "Too low" in chunk:
                low = current_guess + 1
            elif "Too high" in chunk:
                high = current_guess - 1
            elif "Correct" in chunk:
                elapsed = time.perf_counter() - start_time
                print(f"\n[BOT] Found: {current_guess} | Guesses: {guess_count} | Time: {elapsed:.4f}s")
                break

            if "Enter your guess" in chunk:
                if high is None:
                    print("[BOT] ERROR: Range not detected.")
                    break
                current_guess = (low + high) // 2
                guess_count += 1
                print(f"[BOT] Guess #{guess_count}: {current_guess}  (low={low}, high={high})")
                sock.sendall((str(current_guess) + "\n").encode("utf-8"))
                buffer = b""

    except KeyboardInterrupt:
        print("\n[BOT] Interrupted.")
    finally:
        sock.close()


if __name__ == "__main__":
    host, port = parse_args()
    run_client(host, port)