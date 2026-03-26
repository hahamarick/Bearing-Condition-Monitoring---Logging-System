from ast import Global
from PyQt5 import QtWidgets, QtCore
from ui.Ui_Datetime import Ui_Form as DateTime
from ui.Ui_Report import Ui_Form as Report
from ui.Ui_QRCode2 import Ui_Form as QRCode
from ui.Ui_test import Ui_MainWindow  as test
from utility.SerialSource import *
from utility.SignalSoruce import *
import sys
import datetime
import time

class MainWindow(QRCode):
    def __init__(self, main_window):
        self.setupUi(main_window)        
        self.timer1 = QtCore.QTimer()
        self.timer2 = QtCore.QTimer()
        self.timer1.timeout.connect(lambda: self.timer_test("timer_1"))
        self.timer2.timeout.connect(self.main_loop)
        pass

    def get_user_info(self):
        context = self.QRCodeText_user.toPlainText()
        self.QRCodeText_user_2.setText(context)
        self.timer1.start(100)
        #self.QRCodeText_machine.setFocus()
        pass

    def get_machine_info(self):
        context = self.QRCodeText_machine.toPlainText()
        self.QRCodeText_machine_2.setText(context)
        #self.QRCodeText_event.setFocus()
        pass

    def get_event_info(self):
        self.timer2.stop()
        context = self.QRCodeText_user.toPlainText()
        print(self.QRCodeText_user_2.setText(context))
        pass

    def timer_test(self, context):        
        for i in range(10):
            if i >= 9:
                self.timer1.stop()
            print(context, i)
        pass

    def main_loop(self):
        print(datetime.datetime.now())        

    def test(self):
        app = QtWidgets.QApplication(sys.argv)
        main_window = QtWidgets.QMainWindow()
        ui = MainWindow(main_window)
        main_window.show()
    
        ui.pushButtonQRCodeSure.clicked.connect(ui.get_event_info)
        ui.timer2.start(100)
        ui.QRCodeText_user.textChanged.connect(ui.get_event_info)
        sys.exit(app.exec_())

# class QTypeSignal(QtCore.QObject):
#     sendmsg = QtCore.pyqtSignal(str)
#     def __init__(self):
#         super(QTypeSignal, self).__init__()

#     def run(self, msg):
#         self.sendmsg.emit(msg)

class TestWindow(test):
    rising = QtCore.pyqtSignal()
    sendmsg = QtCore.pyqtSignal()
    def __init__(self, main_window):
        self.setupUi(main_window)   
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.main_loop)       
        self.pushButton_1.pressed.connect(self.pressed_stat) 
        self.pushButton_1.released.connect(self.released_stat)

        self.btn_action = int(False)
        self.btn_action_one = int(False)
        self.btn_1_state = "Watting"
        self.btn_2_state = "Watting"
        self.change_button_color(self.pushButton_1, "rgb(255, 255, 255)")
        self.change_button_color(self.pushButton_2, "rgb(255, 255, 255)")

        # if True:
        #     self.SERIAL_DATA = None
        #     self.ser = serial.Serial(COM_PORT, BAUD_RATES)
  
        self.ser = SerialSource(PORT='COM3', BAUDRATE=9600)
        self.ser.connect()
        self.ser_timer = QtCore.QTimer()
        self.ser_timer.timeout.connect(self.get_serial_data)        

        self.rising = QTypeSignal()
        self.rising.sendmsg.connect(self.signal_function)
        self.falling = QTypeSignal()
        self.falling.sendmsg.connect(self.signal_function)
        
    def signal_function(self, msg=""):
        print(msg + " send signal success!".upper())
                
    def timer_start(self):
        self.timer.start(100)
        pass

    def timer_end(self):
        self.timer_end()
        pass

    def pressed_stat(self):
        print("button pressed !".upper())
        self.btn_1_state = "Running"
        pass

    def released_stat(self):
        print("button released !".upper())
        self.btn_1_state = "Stopping"
        pass

    def test(self):
        self.pushButton.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        pass

    def change_button_color(self, btn, rgb="rgb(255, 255, 0)"):
        btn.setStyleSheet("QPushButton {\n"
            "background-color: %s;\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "}"%(rgb))

    def btn_sate_process(self, label, btn_state, btn):
        if btn_state is None or label is None or btn is None:
            print("It's something wrong!".upper())
        else:            
            if btn_state == "Watting":
                label.setText("Waitting State")
                self.change_button_color(btn, "rgb(180, 180, 180)")
            if btn_state == "Running":
                dt = datetime.datetime.now().strftime("%Y-%m-%d, %H:%M:%S")
                label.setText("Running State : %s"%(dt))
                self.change_button_color(btn, rgb="rgb(255, 255, 0)")
            if btn_state == "Stopping":
                label.setText("Stopping State")
                self.change_button_color(btn, rgb="rgb(0, 255, 0)")                     
            pass
        return btn_state

    def get_serial_data(self):
        data = self.ser.get_serial_data()
        if data is not None:
            self.SERIAL_DATA = int(data)        
        else:
            self.SERIAL_DATA = None
            self.ser_timer.stop()
        pass

    def signal_state(self, btn_state):
        self.btn_action_one = self.btn_action
        if False:
            self.btn_action = self.pushButton_ONOFF.isDown()
            pass
        else:
            self.btn_action = self.SERIAL_DATA
            pass

        if self.btn_action_one == 0 and self.btn_action == 1:
            print("上升訊號")
            btn_state = "Running"
            self.rising.run("上升訊號")
        elif self.btn_action_one == 1 and self.btn_action == 0:
            print("下降訊號")
            btn_state = "Stopping"
            self.falling.run("上升訊號")
        else:
            btn_state = btn_state
        return btn_state

    def main_loop(self):
        self.btn_1_state = self.signal_state(self.btn_1_state)
        self.btn_1_state = self.btn_sate_process(self.label, self.btn_1_state, self.pushButton_1)
        pass     


if __name__ == "__main__":    
    app = QtWidgets.QApplication(sys.argv)
    windows = QtWidgets.QMainWindow()
    ui = TestWindow(windows)
    windows.show()
    ui.timer.start(100)
    ui.ser_timer.start(80)
    sys.exit(app.exec_())



















    # app = QtWidgets.QApplication(sys.argv)
    # main_window = QtWidgets.QMainWindow()
    # ui = MainWindow(main_window)

    # ##----- Report Test ----#
    # # dt = datetime.datetime.now()
    # # ui.dateTimeEdit_start.setDateTime(QtCore.QDateTime(dt.year, dt.month, dt.day, dt.hour, 0, 0))
    # # ret = ui.dateTimeEdit_start.dateTime().toString("yyyyMMddhhmmss")
    # # print(ret)
    # ##----- Report Test End ----#
    
    # #----- Report Test ----#
    # ui.lineEdit_datetime.setText("test")
    # for i in range(10):
    #     for j in range(10):
    #         data = QtWidgets.QTableWidgetItem(str(i*j))
    #         ui.report_table.setItem(i, j, data)
    # #----- Report Test End----#

    # main_window.show()
    # sys.exit(app.exec_())




    # app = QtWidgets.QApplication(sys.argv)
    # barcode = QRCodeSource()



    # imgFileName = r"C:\Users\User\Dropbox\CODE\Case\立霸\utility\test2.png"
    # image = Image.open(imgFileName)
    # barcodes = barcode.decode(image)
    # for barcode in barcodes:
    #     barcodeData = barcode.data.decode("utf-8")
    #     print(barcodeData)
    # pass

    # ui_panel_one.QRCodeText.setText(barcodeData)
    # font = ui_panel_one.QRCodeText.font()      # lineedit current font
    # font.setPointSize(24)                      # change it's size
    # ui_panel_one.QRCodeText.setFont(font)  
    # main_window.show()
    # sys.exit(app.exec_())