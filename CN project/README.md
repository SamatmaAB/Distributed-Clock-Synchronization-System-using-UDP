# Distributed UDP Clock Synchronization

This project implements a precise client-server clock synchronization protocol (similar to SNTP) over UDP. It measures the round-trip network delay and the clock time offset between a client and a server. 

Recently, this program has been optimized for extreme local precision measurement using Python's hardware-level `time.perf_counter_ns()` clock and 64-bit integer packing, allowing sub-microsecond precision without any floating point decimal truncation.

## Files and Architecture

* **`server.py`**: The UDP server that acts as the time reference. It listens for requests, unpacks the client's timestamp, records its exact receive-time and send-time, and sends all timestamps back to the client.
* **`client.py`**: The client that pings the server. It keeps track of when the packet was sent and when the response is received. It uses these 4 unique timestamps to calculate the true network `delay` separately from the actual un-synchronized `offset` between the two clocks.
* **`protocol.py`**: Handles all low-level network conversions. Uses Python's `struct` library to pack the hyper-precise nanosecond integers into binary (`!Q` and `!QQQ` formats) so they can be transmitted over the UDP socket without losing precision.
* **`stats.py`**: Reads the entire array of delays and offsets off the client's pings to evaluate and display analytical metrics: Average Delay, Mean Offset, Jitter (Standard Deviation), and Estimated Drift in microsecond/second rate (PPM).
* **`config.py`**: A centralized configuration file holding all the default constants (like Port `12345`, Buffer Sizes, and Default Ping Count).

## How to Run

1. **Start the Server**
   Open a terminal and start the server:
   ```bash
   python server.py
   ```
   *(It will listen indefinitely until you press `Ctrl+C`)*

2. **Run the Client**
   Open a **second** terminal and run the client script to ping the server on your local machine (`127.0.0.1`):
   ```bash
   python client.py 127.0.0.1
   ```

### Important Note on Clock Precision
This system uses `time.perf_counter_ns()` to provide hyper-accurate fractional millisecond tracking. Because `perf_counter` tracks hardware *uptime* rather than wall-clock time, running the system across two **different** computers will result in the "Clock Offset" measuring the difference in their boot times! If wall-clock synchronization across different machines is required, the script should be configured to use `time.time_ns()`.
