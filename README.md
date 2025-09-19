# UDP/TCP/ICMP Latency & Loss Analyzer (Python)

**Python Network Diagnostics — UDP/TCP/ICMP “Pingers”**  
Implemented clients & servers that measure per-ping RTT with **min/avg/max** and **packet-loss%**, enforce **1s timeouts**, include **loss-simulating UDP/TCP servers**, and a **thread-per-connection TCP server** for concurrent clients.

**Raw-Socket ICMP Ping & Error Insights**  
Crafted ICMP echo logic with checksum, reported **ms-level RTT**, and decoded **Destination Unreachable** variants (network/host/protocol/port) for actionable diagnostics.

---

**Assignment brief:** [assignment_question.pdf](./assignment_question.pdf)  
**Report:** [Prg-Asg1-CS24MTECH11021-CS24MTECH14011-SM24MTECH14005.pdf](./Prg-Asg1-CS24MTECH11021-CS24MTECH14011-SM24MTECH14005.pdf)

## Quick start
```bash
# UDP servers
python3 UDPPingerServer.py
python3 UDPPingerModifiedServer.py

# UDP client
python3 UDPPingerClient.py

# TCP servers (threaded)
python3 TCPPingerServer.py
python3 TCPPingerModifiedServer.py

# TCP client
python3 TCPPingerClient.py

# ICMP (raw sockets usually need sudo)
# sudo python3 ICMPPingerServer.py

