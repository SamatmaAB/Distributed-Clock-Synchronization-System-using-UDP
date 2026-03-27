import statistics
import time

def evaluate_sync_metrics(delays, offsets, t1_times):
    if not offsets:
        return None
        
    avg_delay = statistics.mean(delays)
    avg_offset = statistics.mean(offsets)
    
    jitter = statistics.stdev(offsets) if len(offsets) > 1 else 0.0
    
    drift = 0.0
    if len(offsets) > 1:
        mean_t = statistics.mean(t1_times)
        sum_xy = sum((t - mean_t) * (o - avg_offset) for t, o in zip(t1_times, offsets))
        sum_xx = sum((t - mean_t)**2 for t in t1_times)
        
        if sum_xx != 0:
            drift = sum_xy / sum_xx  # sec/sec
            
    drift_ppm = drift * 1_000_000
    
    return {
        'avg_delay': avg_delay,
        'avg_offset': avg_offset,
        'jitter': jitter,
        'drift_ppm': drift_ppm,
        'drift': drift,
    }

def display_statistics(stats, num_pings, successful_pings):
    print("\n" + "=" * 45)
    print("Synchronization Results and Accuracy Evaluation")
    print("=" * 45)
    
    if not stats:
        print("No successful responses received. Cannot evaluate.")
        return
        
    print(f"Successful Pings : {successful_pings}/{num_pings}")
    print(f"Average Delay    : {stats['avg_delay'] * 1000:.9f} ms")
    print(f"Mean Offset      : {stats['avg_offset'] * 1000:.9f} ms")
    print(f"Jitter (StdDev)  : {stats['jitter'] * 1000:.9f} ms")
    print(f"Estimated Drift  : {stats['drift_ppm']:.9f} PPM (us/s)")
    
    current_time = time.time()
    compensated_time = current_time + stats['avg_offset']
    print(f"\nCurrent Local Time   : {current_time:.6f}")
    print(f"Compensated Net Time : {compensated_time:.6f}")
