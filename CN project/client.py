import socket
import time
import argparse
from protocol import encode_request, decode_response
from stats import evaluate_sync_metrics, display_statistics
from config import DEFAULT_PORT, DEFAULT_PINGS, DEFAULT_TIMEOUT, DEFAULT_INTERVAL, BUFFER_SIZE
from clock import SoftwareClock

def sync_clock(server_ip, port=DEFAULT_PORT, num_pings=DEFAULT_PINGS, timeout=DEFAULT_TIMEOUT, interval=DEFAULT_INTERVAL):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    server_address = (server_ip, port)
    
    offsets = []
    delays = []
    t1_times = []
    
    print(f"Pinging {server_ip}:{port} {num_pings} times with {interval}s interval...\n")
    print(f"{'Ping':<6} | {'Delay (ms)':<15} | {'Offset (ms)':<15}")
    print("-" * 45)
    
    for i in range(num_pings):
        t1 = time.perf_counter_ns()
        request_data = encode_request(t1)
        
        try:
            sock.sendto(request_data, server_address)
            response_data, _ = sock.recvfrom(BUFFER_SIZE)
            t4 = time.perf_counter_ns()
            
            orig_t1, t2, t3 = decode_response(response_data)
            
            if orig_t1 != t1:
                print(f"{i+1:<6} | Mismatched T1 timestamp")
                continue
            
            delay = ((t4 - t1) - (t3 - t2)) / 1e9
            offset = (((t2 - t1) + (t3 - t4)) / 2) / 1e9
            
            delays.append(delay)
            offsets.append(offset)
            t1_times.append(t1 / 1e9)
            
            print(f"{i+1:<6} | {delay * 1000:13.9f} | {offset * 1000:13.9f}")
            
        except socket.timeout:
            print(f"{i+1:<6} | {'Request timed out':<15} | {'-':<15}")
        except ValueError as e:
            print(f"{i+1:<6} | Error: {e}")
        except Exception as e:
            print(f"{i+1:<6} | Error: {e}")
            
        if i < num_pings - 1:
            time.sleep(interval)
            
    sock.close()
    
    stats = evaluate_sync_metrics(delays, offsets, t1_times)
    display_statistics(stats, num_pings, len(offsets))
    
    if stats:
        base_time = time.time()
        clock = SoftwareClock(base_time, stats['avg_offset'], stats['drift'])
        
        print("\n" + "-" * 67)
        print("Starting 5-second Software Clock Drift Correction Demo...")
        print("-" * 67)
        print(f"{'Local Time (s)':<20} | {'Corrected Time (s)':<20} | {'Correction (ms)':<15}")
        print("-" * 67)
        
        for _ in range(5):
            local_t = time.time()
            corrected_t = clock.get_time()
            diff_ms = (corrected_t - local_t) * 1000
            print(f"{local_t:<20.6f} | {corrected_t:<20.6f} | {diff_ms:+.6f}")
            time.sleep(1)
        print("-" * 67 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Distributed Clock Sync Client (UDP)")
    parser.add_argument("server", type=str, help="IP address or hostname of the server")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Server port")
    parser.add_argument("--count", type=int, default=DEFAULT_PINGS, help="Number of ping requests to send")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="Timeout in seconds for each request")
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL, help="Interval between requests in seconds")
    
    args = parser.parse_args()
    sync_clock(args.server, args.port, args.count, args.timeout, args.interval)
