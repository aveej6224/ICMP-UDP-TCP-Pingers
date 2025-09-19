from socket import *
import os
import sys
import struct
import time
import select
import binascii
from datetime import datetime

ICMP_ECHO_REQUEST = 8

def checksum(string):
    csum = 0
    countTo = (len(string) // 2) * 2
    count = 0
    while count < countTo:
        thisVal = string[count+1] * 256 + string[count]
        csum = csum + thisVal
        csum = csum & 0xffffffff
        count = count + 2
    if countTo < len(string):
        csum = csum + string[len(string) - 1]
        csum = csum & 0xffffffff
    csum = (csum >> 16) + (csum & 0xffff)
    csum = csum + (csum >> 16)
    answer = ~csum
    answer = answer & 0xffff
    answer = answer >> 8 | (answer << 8 & 0xff00)
    return answer

def receiveOnePing(mySocket, ID, timeout, destAddr):
    timeLeft = timeout
    while True:
        startedSelect = time.time()
        whatReady = select.select([mySocket], [], [], timeLeft)
        howLongInSelect = (time.time() - startedSelect)
        if whatReady[0] == []:  # Timeout
            return "Request timed out."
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

def sendOnePing(mySocket, destAddr, ID):
    # Header is type (8), code (8), checksum (16), id (16), sequence (16)
    myChecksum = 0
    # Make a dummy header with a 0 checksum
    # struct -- Interpret strings as packed binary data
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, ID, 1)
    data = struct.pack("d", time.time())
    # Calculate the checksum on the data and the dummy header.
    myChecksum = checksum(header + data)
    # Get the right checksum, and put it in the header
    if sys.platform == 'darwin':
        # Convert 16-bit integers from host to network byte order
        myChecksum = htons(myChecksum) & 0xffff
    else:
        myChecksum = htons(myChecksum)
    header = struct.pack("bbHHh", ICMP_ECHO_REQUEST, 0, myChecksum, ID, 1)
    packet = header + data
    mySocket.sendto(packet, (destAddr, 1))  # AF_INET address must be tuple, not str

def doOnePing(destAddr, timeout):
    icmp = getprotobyname("icmp")
    # SOCK_RAW is a powerful socket type. For more details:
    # http://sockraw.org/papers/sock_raw
    mySocket = socket(AF_INET, SOCK_RAW, icmp)
    myID = os.getpid() & 0xFFFF  # Return the current process ID
    sendOnePing(mySocket, destAddr, myID)
    delay = receiveOnePing(mySocket, myID, timeout, destAddr)
    mySocket.close()
    return delay

def ping(host, timeout=1):
    # timeout=1 means: If one second goes by without a reply from the server,
    # the client assumes that either the client's ping or the server's pong is lost
    dest = gethostbyname(host)

    number_of_pings = int(input("Enter number of pings to be sent:"))

    rtts = []
    lost_packets = 0

    print("Pinging " + dest + " using Python:")
    print("")

    initial_start_time = datetime.now().timestamp()

    # Send ping requests to a server separated by approximately one second
    for i in range(1,number_of_pings+1):
        print(f"Ping {i}...")
        delay = doOnePing(dest, timeout)
        # Check if response is error message
        if type(delay) is str:
            print(delay)
            lost_packets += 1
        else:
            print(f"Reply from {dest}: time = {delay:.3f} ms")
            rtts.append(delay)

        time.sleep(1)  # one second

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

ping("127.0.0.1")