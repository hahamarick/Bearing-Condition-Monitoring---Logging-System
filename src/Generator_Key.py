from PyQt5 import QtWidgets
from ui.Ui_Security import Ui_Form as Security
from utility.SecuritySource import *
import sys

class MainWindow(Security):
    def __init__(self, main_window):
        self.setupUi(main_window)        
        self.address = GetMAC()
        self.lineEdit_address.setText(self.address)
        #---- 定義button訊號發射 ----#
        self.pushButton_license.clicked.connect(self.create_product_icense)
        
    def create_product_icense(self):
        res = productLicense(TaxID=self.lineEdit_TaxID.text(), address=self.address)
        if res is not None:
            QtWidgets.QMessageBox.about(None, "警告", "建立License.txt成功!")
        else:
            QtWidgets.QMessageBox.about(None, "警告", "建立License.txt失敗!")
            pass
        pass


if __name__ == "__main__":    
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui = MainWindow(main_window)
    main_window.show()
    sys.exit(app.exec_())
