from PyQt5 import QtWidgets, QtCore
from ui.Ui_InnerMeasurement import Ui_InnerMeasurement


class InnerMeasurement(Ui_InnerMeasurement):
    def __init__(self, main_window):
        #super(InnerMeasurement, self).__init__()
        self.setupUi(main_window)
        self.pushButtonSize.setCheckable(True)
        self.pushButtonDiffCycle.setCheckable(True)    
        pass

    def change_lcdNumber_value(self, value):    
        self.lcdNumberMeasurement.display(value) 
        pass  


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui_panel_one = InnerMeasurement(main_window)
    main_window.show()
    sys.exit(app.exec_())