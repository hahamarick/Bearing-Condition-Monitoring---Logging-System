import serial


class SerialSource(object):
    def __init__(self, PORT='COM1', BAUDRATE=9600, TIMEOUT=3) -> None:
        self.ser = None
        self.PORT = PORT
        self.BAUDRATE = BAUDRATE
        self.TIMEOUT = TIMEOUT
        self.IS_CONNECTED = False
        pass

    def connect(self):
        try:
            self.ser = serial.Serial(port=self.PORT, baudrate=self.BAUDRATE, timeout=self.TIMEOUT)
            self.IS_CONNECTED = True
        except:
            print("Serial communication failure!".upper())    
            print("Please check your com port!".upper())
            self.IS_CONNECTED = False
        pass

    def get_serial_data(self, method=None, second=1):
        if self.ser is None:
            self.close()
            self.connect()
        try:
            data = self.ser.read()            
        except:
            print("get serial data failure, maybe is timeout".upper())
            return None
        return data

    def close(self):
        if not(self.ser is None):
            self.ser.close()
        pass


if __name__ == "__main__":  
    import time
    import datetime

    ser = SerialSource(PORT='COM3', BAUDRATE=9600)
    ser.connect()
    while True:
        data = ser.get_serial_data()
        print(datetime.datetime.now())
        print(data)
        # time.sleep(1)
    pass