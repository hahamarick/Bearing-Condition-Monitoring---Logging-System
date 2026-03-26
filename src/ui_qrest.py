from PyQt5 import QtWidgets, QtCore
from ui.Ui_QRCode2 import Ui_Form as QRCode
from utility.QRCodeSource import QRCodeSource
import sys
import datetime

class MainWindow(QRCode):
    def __init__(self, main_window):
        self.setupUi(main_window)        
        self.qr_info = QRCodeSource.getQRCodeInformation(self, FilePath=r'QRCodeInfo.csv')
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.main_loop)

        self.timer1 = QtCore.QTimer()
        self.timer1.timeout.connect(lambda: self.timer_test("timer_1"))
        pass

    def get_dictKey(self, listData, key):
        for data in listData:
            #print(data)
            for k, v in data.items():
                if k == key:
                    #print(k, v) 
                    return v
        return None

    def get_qr_info_text(self, context, qrdata, objEditLine):
        result = self.get_dictKey(qrdata, context)
        if result is not None:
            print(context, result)
            objEditLine.setText(result)
        else:
            objEditLine.setText(None)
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
        print(self.qr_info)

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
        #print(datetime.datetime.now())
        context = self.QRCodeText_user.toPlainText().split('\n')[0]
        #print(context)
        ui.QRCodeText_user.textChanged.connect(lambda:self.get_qr_info_text(context, 
                                                self.qr_info["操作者職號"], 
                                                self.QRCodeText_user_2))
        #ui.pushButtonQRCodeSure.clicked.connect(ui.get_event_info)

if __name__ == "__main__":    
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui = MainWindow(main_window)
    main_window.show()
    ui.timer.start(100)    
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