import socket
import random

server_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)

server_socket.bind(('', 12001))
server_socket.listen(5)

while True:
    connection , address = server_socket.accept()
    print (f"Connection with server {address} established")
    try:
        while True:
            # Generate a random number between 1 to 10 (both inclusive)
            rand = random.randint(1, 10)
            # Receive the client packet  
            message = connection.recvfrom(1024)[0]
            if message:
                print("Received ping message from " , address ," and message is " , message)
                # Capitalize the message from the client
                message = message.upper()
                # If rand is greater than 8, we consider the packet lost and do not respond to the client
                if rand > 8:
                    continue 
                # Otherwise, the server response
                connection.send(message)
            else:
                break
            
    finally:
        print (f"Connection with server {address} closed")
        connection.close()


