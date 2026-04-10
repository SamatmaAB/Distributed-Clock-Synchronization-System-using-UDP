import socket
import time
import argparse
from protocol import decode_request, encode_response
from config import DEFAULT_HOST, DEFAULT_PORT, BUFFER_SIZE

def start_server(host=DEFAULT_HOST, port=DEFAULT_PORT):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((host, port))
    
    print(f"Server listening on {host}:{port} for time synchronization requests...")
    
    seen_addresses = set()
    
    try:
        while True:
            data, addr = sock.recvfrom(BUFFER_SIZE)
            t2 = time.perf_counter_ns()
            
            try:
                t1 = decode_request(data)
                t3 = time.perf_counter_ns()
                response = encode_response(t1, t2, t3)
                sock.sendto(response, addr)
                
                if addr[0] not in seen_addresses:
                    print(f"\nReceived synchronization request from {addr}")
                    seen_addresses.add(addr[0])
                    
                print(f"  -> T1 (Client Sent): {t1} | T2 (Server Recv): {t2} | T3 (Server Sent): {t3}")
                
            except ValueError as e:
                print(f"Error from {addr}: {e}")
                
    except KeyboardInterrupt:
        print("\nServer shutting down.")
    finally:
        sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Distributed Clock Sync Server (UDP)")
    parser.add_argument("--host", type=str, default=DEFAULT_HOST, help="Host interface to bind to")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Port to listen on")
    args = parser.parse_args()
    
    start_server(args.host, args.port)
