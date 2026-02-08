# ARP Spoofing Detection Project (Upgraded Version)

This is an upgraded, more realistic implementation of the ARP spoofing
detection system described in your term project.

## Features

- Hybrid passive + active ARP detection
- Persistent logging of events and alerts
- Configurable interface and gateway via `config.json`
- Simple log analysis script to summarize alerts
- Modular code structure in `src/`

## Files

- `config.json`          : Configuration (interface, gateway, log paths)
- `src/logger_util.py`   : Logging helper
- `src/arp_detector.py`  : Main ARP spoofing detector
- `src/analyze_logs.py`  : Offline alert summary script
- `logs/`                : Will contain runtime logs
- `data/`                : Placeholder for any pcap files or experiments

## Requirements

- Python 3
- `scapy` library (`pip install scapy`)
- Root privileges to sniff on the network interface

## How to Run (in SEED VM)

1. Edit `config.json` and set:
   - `iface` to your interface name (e.g., `eth0`, `ens33`, etc.)
   - `verification.gateway_ip` to your LAN gateway (e.g., `192.168.56.1`)

2. Run the detector:

   ```bash
   cd src
   sudo python3 arp_detector.py
   ```

3. Launch ARP spoofing from attacker VM using `arpspoof`:

   ```bash
   sudo arpspoof -i eth0 -t VICTIM_IP GATEWAY_IP
   ```

4. Watch detector output + logs in `../logs/`.

5. After experiments, summarize alerts:

   ```bash
   cd src
   python3 analyze_logs.py
   ```

## Notes

- Active verification sends ARP who-has queries; if no valid reply is
  received, the mapping is treated as suspicious and an alert is raised.
- This structure is closer to what you would show in a real-world
  security prototype or research project.
