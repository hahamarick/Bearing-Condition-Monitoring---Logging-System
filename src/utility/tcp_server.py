from socket import *
from time import ctime

HOST = '127.0.0.1'
PORT = 21567
BUFSIZE = 2
ADDR = (HOST, PORT)

tcpSerSock = socket(AF_INET, SOCK_STREAM)
tcpSerSock.bind(ADDR)
tcpSerSock.listen(5)

while True:
    print('watiing for connection...')
    tcpCliSock, addr = tcpSerSock.accept()
    print('...connected from:', addr)

    while True:
        data = tcpCliSock.recv(BUFSIZE)
        if not data:
            print("Something is no data!".upper())
            break
        tcpCliSock.send(bytes('[%s] %s' % (ctime(), data), 'ascii'))
    tcpCliSock.close()
tcpSerSock.close()
    
