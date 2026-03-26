import socket
import time

def getSensorData(tcpClient, msg, buff=1024):
    tcpClient.send(msg)
    data = tcpClient.recv(1024)
    return data


def dataConvet(data):
    return (data.decode('utf-8').rstrip()).split(',')


HOST = '192.168.0.100'
PORT = 64000
BUFSIZE = 1024
ADDR = (HOST, PORT)

clientsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
clientsock.connect(ADDR)

MSG = "M0\r\n"
MSG = bytes(MSG, 'ascii')

while True:
    if False:
        clientsock.send(MSG)
        data = clientsock.recv(BUFSIZE) 
        pass
    else:
        data = getSensorData(clientsock, MSG)
        pass

    data = dataConvet(data)
    print ("received message:", float(data[1]) / 10000)
    time.sleep(0.05)

clientsock.close()





# count = 0
# while count <= 10:
#     clientsock.send(MSG)
#     data = clientsock.recv(4096)
#     if not data:
#         print("it's no data!".upper())
#         break
#     print ("received message:", data.decode('utf-8'))
#     count += 1
