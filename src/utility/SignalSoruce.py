from PyQt5 import QtWidgets, QtCore

class QTypeSignal(QtCore.QObject):
    sendmsg = QtCore.pyqtSignal(str)
    def __init__(self):
        super(QTypeSignal, self).__init__()

    def run(self, msg):
        self.sendmsg.emit(msg)

