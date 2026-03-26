from ipaddress import ip_address
import socket
import time

class SensorSource(object):
    def __init__(self, ip, port):
        self.testvalue = 10
        self.clientsock = None
        self.host = ip
        self.port = port
        self.buffer = 1024
        self.SensorNo = 0
        pass

    def connect(self):
        ADDR = (self.host, self.port)
        self.clientsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.clientsock.connect(ADDR)
        except:
            self.clientsock = None
        pass

    def disconnect(self):
        if self.clientsock is not None:
            self.clientsock.close()
        pass

    def checkConnect(self):
        pass

    def dataConvet(self, data):        
        Value = []
        data = (data.decode('utf-8').rstrip()).split(',')
        for i in range(1, len(data)):
            Value.append(float(data[i]) / 10000)
        return {'Sensor': data[0], 'Value': Value}
    
    def getSensorData(self, msg='M0\r\n'):
        if self.clientsock is None:
            print("sensor connect failure!".upper())
            return None
        if isinstance(msg, str):
            msg = bytes(msg, 'ascii')
        self.clientsock.send(msg)
        data = self.clientsock.recv(self.buffer)
        if len(data) < 1:
            print("get sensor data failure!".upper())
            return None
        return self.dataConvet(data)

    def SensorZero(self, msg='SW,01,001,+000000001\r\n'):
        if self.clientsock is None:
            print("Sensor connection error!".upper())
            return None
        if isinstance(msg, str):
            msg = bytes(msg, 'ascii')
        
        self.clientsock.send(msg)
        rsp = self.clientsock.recv(self.buffer)
        if rsp is None:
            print("sensor zero failure!".upoper())
        

if __name__ == '__main__':
    sensor = SensorSource(ip='192.168.0.100', port=64000)
    sensor.connect()



    if False:
        for i in range(10):
            data = sensor.getSensorData(msg="M0\r\n")
            print(data)
            time.sleep(1)
        sensor.disconnect()
    elif True:
        msg='SW,01,001,+000000001\r\n'
        sensor.SensorZero()
    pass


"""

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

"""