import socket
import random
import threading

def handle_client(connection,address):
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
                # Send the server response
                connection.send(message)
            else:
                break
            
    finally:
        print (f"Connection with server {address} closed")
        connection.close()


server_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)

server_socket.bind(('', 12001))
server_socket.listen(5)

while True:
    connection , address = server_socket.accept()
    print (f"Connection with server {address} established")

    client_thread = threading.Thread(target = handle_client, args = (connection,address))
    client_thread.start()
