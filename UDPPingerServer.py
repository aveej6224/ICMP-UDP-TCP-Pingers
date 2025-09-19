# We will need the following module to generate randomized lost packets import random
import random
from socket import *
# Create a UDP socket
# Notice the use of SOCK_DGRAM for UDP packets
serverSocket = socket(AF_INET, SOCK_DGRAM)
# Assign IP address and port number to socket
serverSocket.bind(('', 12000))
while True:
# Generate a random number between 1 to 10 (both inclusive)
    rand = random.randint(1, 10)
# Receive the client packet along with the address it is coming from 
    message, address = serverSocket.recvfrom(1024)
    print("Received ping message from " , address ," and message is " , message)
# Capitalize the message from the client
    message = message.upper()
# If rand is greater than 8, we consider the packet lost and do not respond to the client
    if rand > 8:
        continue 
# Otherwise, the server response
    serverSocket.sendto(message, address)