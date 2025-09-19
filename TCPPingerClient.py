import socket
from socket import *
from datetime import datetime
from socket import *
import os
import struct
import time
import select

def receiveOnePing(mySocket, timeout):
    timeLeft = timeout
    while True:
        startedSelect = time.time()
        whatReady = select.select([mySocket], [], [], timeLeft)
        howLongInSelect = (time.time() - startedSelect)
        if whatReady[0] == []:  # Timeout
            return "Request1 timed out."
        timeReceived = time.time()
        recPacket, addr = mySocket.recvfrom(1024)

        # Fetch the ICMP header from the IP packet
        icmpHeader = recPacket[20:28]
        type, code, checksum, packetID, sequence = struct.unpack("bbHHh", icmpHeader)
    
        if type == 0:  # Echo reply
            bytesInDouble = struct.calcsize("d")
            timeSent = struct.unpack("d", recPacket[28:28 + bytesInDouble])[0]
            rtt = (timeReceived - timeSent) *1000  # RTT in milliseconds
            return rtt
        elif type == 3:  # Destination unreachable
            if code == 0:
                return "Destination network unreachable"
            elif code == 1:
                return "Destination host unreachable"
            elif code == 2:
                return "Destination protocol unreachable"
            elif code == 3:
                return "Destination port unreachable"
            else:
                return "Destination unreachable, code {}".format(code)
        else:
            return "Error: ICMP type {}".format(type)
        timeLeft = timeLeft - howLongInSelect
        if timeLeft <= 0:
            return "Request timed out."
        

# server_address = "127.0.0.1"
server_address = "192.168.187.129"
server_port = 12001

client_socket = socket(AF_INET,SOCK_STREAM)
client_socket.connect((server_address,server_port))
client_socket.settimeout(1)

number_of_pings = int(input("Enter number of pings to be sent:"))

rtts = []
lost_packets = 0

initial_start_time = datetime.now().timestamp()
for i in range(1,number_of_pings+1):
    start_time = datetime.now()

    message = f"ping{i} sent at {start_time}"

    print (f"Sending ping{i} at time {start_time}")

    client_socket.send(message.encode())

    try:
        data, addr =  client_socket.recvfrom(1024)

        end_time = datetime.now()

        rtt = (end_time.timestamp() - start_time.timestamp())*1000
        rtts.append(rtt)

        print (f"Received ping response '{data.decode()}' at time {end_time}")
        print (f"RTT for PING{i} = {rtt:.3f} ms \n")

    except timeout:
        lost_packets += 1
        myICMPSocket = socket(AF_INET, SOCK_RAW, getprotobyname("icmp"))
        print (receiveOnePing(myICMPSocket, 1))
        # print (f"Received timeout for PING{i}\n")

final_end_time = datetime.now().timestamp()

if rtts:
    min_rtt = min(rtts)
    max_rtt = max(rtts)
    avg_rtt = sum(rtts) / len(rtts)
    print(f"\nRTT Statistics:")
    print(f"Min RTT: {min_rtt:.3f} ms")
    print(f"Max RTT: {max_rtt:.3f} ms")
    print(f"Average RTT: {avg_rtt:.3f} ms")

packet_loss_rate = (lost_packets / number_of_pings) * 100
print(f"Packet Loss Rate: {packet_loss_rate:.2f}% \n")

total_time_for_all_pings = (final_end_time - initial_start_time)
print(f"Total time to send {number_of_pings} pings = {total_time_for_all_pings:.3f} s \n")

client_socket.close()


