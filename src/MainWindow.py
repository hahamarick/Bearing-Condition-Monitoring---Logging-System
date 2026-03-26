from PIL import Image
from PyQt5 import QtWidgets, QtCore
from Windows import *
from ui.Ui_MainWindow import Ui_MainWindow
from utility.SensorSoruce import SensorSource
from utility.XMLSource import XMLSource
from utility.Configure import Configure
from utility.SecuritySource import *
from utility.SignalSoruce import *
from utility.SerialSource import *
import sys
import datetime
import numpy as np
import os

class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.panel_set = False
        self.setupUi(self)
        # ---- 建立Config物件
        self.config = Configure(XmlFileName=r'config.xml')
        # ---- 連接視窗 ----
        self.InnerMeasurement = QtWidgets.QMainWindow()
        self.ui_InnerMeasurement = InnerMeasurement(self.InnerMeasurement)
        self.QRCode = QtWidgets.QMainWindow()
        self.ui_QRCode = QRCode(self.QRCode)
        self.DateTime = QtWidgets.QMainWindow()
        self.ui_DateTime = DateTime(self.DateTime)
        self.Report = QtWidgets.QMainWindow()
        self.ui_Report = Report(self.Report)
        self.PanelNo = 0
        self.QRFlag = False
        self.date = None
        self.btn_action = int(False)    # 腳踏板訊號
        self.btn_action_one = int(False)    # 腳踏板前一刻訊號
        self.btn_state = "Watting"    # 腳踏板狀態
        # ---- 建立License物件
        self.LicenseFlag = False
        # ---- 建立感測器物件與連線
        ip = self.config.SensorConnection['Host']
        port = int(self.config.SensorConnection['Port'])
        #print(ip, port)
        self.sensor = SensorSource(ip=ip, port=port)
        if self.config.TestFlag != 1:
            self.sensor.connect()
        if self.sensor.clientsock is None:
            QtWidgets.QMessageBox.about(self, "警告", "感測器連線失敗，請重新檢查連線!\n IP位置:%s Port:%s"%(ip, port))
        # ---- 建立XML物件
        self.xml = XMLSource()
        # ---- 建立QR Code物件
        self.qrcode = QRCodeSource()
        # ---- 建立訊號物件 ---- #
        self.measurement_localtion = 0
        self.connect_list = [0, 0, 0, 0, 0, 0]
        self.rising = QTypeSignal()
        self.falling = QTypeSignal()   
        # ---- 建立通訊連線 ----#
        self.ser = SerialSource(PORT=self.config.COM, BAUDRATE=9600)
        self.ser.connect()
        if not self.ser.IS_CONNECTED:
            QtWidgets.QMessageBox.about(self, "警告", "無法與測量腳踏板連線，請確認線路連接OK並重啟程式\n或是繼續進行測量")
        self.ser_timer = QtCore.QTimer()
        self.ser_timer.timeout.connect(self.get_serial_data)
        self.SERIAL_DATA = 0

        # ---- 定義button視窗訊號發射 ----
        self.Inner_button.clicked.connect(self.show_panel_inner_size)
        self.Outer_button.clicked.connect(self.show_panel_outer_size)
        self.Inner_Distance_button.clicked.connect(self.show_panel_inner_distance)
        self.Inner_Air_button.clicked.connect(self.show_panel_temp)
        self.Report_button.clicked.connect(self.show_panel_datetime)
        self.ui_InnerMeasurement.pushButtonQRCodeScan.clicked.connect(self.QRCodeScan)
        # self.ui_QRCode.pushButtonQRCode_user.clicked.connect(self.get_qr_image_user)
        # self.ui_QRCode.pushButtonQRCode_machine.clicked.connect(self.get_qr_image_machine)
        # self.ui_QRCode.pushButtonQRCode_event.clicked.connect(self.get_qr_image_event)
        self.ui_QRCode.pushButtonQRCodeSure.clicked.connect(self.get_qrcode_data)

        ## InnerMeasurement Panel
        #self.ui_InnerMeasurement.pushButtonSize.clicked.connect(self.change_button_style)
        #self.ui_InnerMeasurement.pushButtonDiffCycle.clicked.connect(self.change_button_style2)
        self.ui_InnerMeasurement.comboBoxMeasurement.currentIndexChanged.connect(self.changeMeasurementTool)
        self.ui_InnerMeasurement.CycleMeasurementStart.clicked.connect(self.SizeMeasurementStart)
        self.ui_InnerMeasurement.CycleMeasurementEnd.clicked.connect(self.SizeMeasurementEnd)
        self.ui_InnerMeasurement.CycleMeasurementStart2.clicked.connect(self.SizeMeasurementStart2)
        self.ui_InnerMeasurement.CycleMeasurementEnd2.clicked.connect(self.SizeMeasurementEnd2)
        self.ui_InnerMeasurement.DiffCycleMeasurementStartA.clicked.connect(self.DiffCycleMeasurementStartA)
        self.ui_InnerMeasurement.DiffCycleMeasurementEndA.clicked.connect(self.DiffCycleMeasurementEndA)
        self.ui_InnerMeasurement.DiffCycleMeasurementStartB.clicked.connect(self.DiffCycleMeasurementStartB)
        self.ui_InnerMeasurement.DiffCycleMeasurementEndB.clicked.connect(self.DiffCycleMeasurementEndB)
        self.ui_InnerMeasurement.DiffCycleMeasurementStartA2.clicked.connect(self.DiffCycleMeasurementStartA2)
        self.ui_InnerMeasurement.DiffCycleMeasurementEndA2.clicked.connect(self.DiffCycleMeasurementEndA2)
        self.ui_InnerMeasurement.DiffCycleMeasurementStartB2.clicked.connect(self.DiffCycleMeasurementStartB2)
        self.ui_InnerMeasurement.DiffCycleMeasurementEndB2.clicked.connect(self.DiffCycleMeasurementEndB2)
        self.ui_InnerMeasurement.pushButtonZero.clicked.connect(self.sensor_zero)
        self.ui_InnerMeasurement.pushButtonRepeat.clicked.connect(self.button_clear)
        self.ui_InnerMeasurement.pushButtonSave.clicked.connect(self.save_record)

        # ---- 設定參數
        self.MeasurementSize = None
        self.MeasurementSize2 = None
        self.MeasurementSize_upper = None
        self.MeasurementSize_lower = None
        self.MeasurementCycle = None
        self.MeasurementCycle2 = None
        self.MeasurementCycle_upper = None
        self.MeasurementCycle_lower = None
        self.DiffCycleValue = None
        self.DiffCycleValue2 = None
        self.DiffCycleValue_upper = None
        self.DiffCycleValue_lower = None

        ## 尺寸與真圓度
        self.SizeStatus = 0
        self.SizeStatus2 = 0
        self.SizeValue = 0
        self.SizeValueArray = list()
        self.SizeValueArray2 = list()
        ## A面
        self.DiffCycleStatusA = 0
        self.DiffCycleValueA = 0
        self.DiffCycleValueArrayA = list()
        self.DiffCycleStatusA2 = 0
        self.DiffCycleValueA2 = 0
        self.DiffCycleValueArrayA2 = list()
        ## B面
        self.DiffCycleStatusB = 0
        self.DiffCycleValueB = 0
        self.DiffCycleValueArrayB = list()
        self.DiffCycleStatusB2 = 0
        self.DiffCycleValueB2 = 0
        self.DiffCycleValueArrayB2 = list()
        self.init_measurement_limit()

        # ---- setting timer ----
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.main_loop)
        self.qr_timer = QtCore.QTimer()
        self.qr_timer.timeout.connect(self.qr_loop)
        self.measurement_items_timer = QtCore.QTimer()
        self.measurement_items_timer.timeout.connect(self.measurement_loacation_state)

    def init_measurement_limit(self):
        self.MeasurementSize_upper = self.config.溝竟尺寸上限
        self.MeasurementSize_lower = self.config.溝竟尺寸下限
        self.MeasurementCycle_upper = self.config.真圓度上限
        self.MeasurementCycle_lower = self.config.真圓度下限
        self.DiffCycleValue_upper = self.config.心差上限
        self.DiffCycleValue_lower = self.config.心差下限
        self.ui_InnerMeasurement.MeasurementSize_upper.setText(str(self.MeasurementSize_upper))
        self.ui_InnerMeasurement.MeasurementSize_lower.setText(str(self.MeasurementSize_lower))
        self.ui_InnerMeasurement.MeasurementCycle_upper.setText(str(self.MeasurementCycle_upper))
        self.ui_InnerMeasurement.MeasurementCycle_lower.setText(str(self.MeasurementCycle_lower))
        self.ui_InnerMeasurement.DiffCycleValue_upper.setText(str(self.DiffCycleValue_upper))
        self.ui_InnerMeasurement.DiffCycleValue_lower.setText(str(self.DiffCycleValue_lower))
        pass

    def get_measurement_limit_from_panel(self):
        self.MeasurementSize_upper = float(self.ui_InnerMeasurement.MeasurementSize_upper.text())
        self.MeasurementSize_lower = float(self.ui_InnerMeasurement.MeasurementSize_lower.text())
        self.MeasurementCycle_upper = float(self.ui_InnerMeasurement.MeasurementCycle_upper.text())
        self.MeasurementCycle_lower = float(self.ui_InnerMeasurement.MeasurementCycle_lower.text())
        self.DiffCycleValue_upper = float(self.ui_InnerMeasurement.DiffCycleValue_upper.text())
        self.DiffCycleValue_lower = float(self.ui_InnerMeasurement.DiffCycleValue_lower.text())
        pass

    def show_panel_inner_size(self):
        self.button_clear()
        self.PanelNo = 0
        self.ui_InnerMeasurement.labelContent.setText("軸承內環溝徑測量")
        self.xml.ItemOrderText = "軸承外環溝徑測量"
        self.InnerMeasurement.show()

    def show_panel_outer_size(self):
        self.button_clear()
        self.PanelNo = 1
        self.ui_InnerMeasurement.labelContent.setText("軸承外環溝徑測量")
        self.xml.ItemOrderText = "軸承外環溝徑測量"
        self.ui_InnerMeasurement.label_4.setText("內徑尺寸(1)")
        self.ui_InnerMeasurement.label_24.setText("內徑尺寸(2)")
        self.ui_InnerMeasurement.label_8.setText("圓筒度(1)(A-B)")
        self.ui_InnerMeasurement.label_31.setText("圓筒度(2)(A-B)")
        self.InnerMeasurement.show()

    def show_panel_inner_distance(self):
        self.button_clear()
        self.PanelNo = 2
        self.xml.ItemOrderText = "軸承內環內徑測量"
        self.ui_InnerMeasurement.labelContent.setText("軸承內環內徑測量")
        self.InnerMeasurement.show()

    def show_panel(self):
        # ---- 設置堆疊布局給self.frame ----
        if not(self.panel_set):
            self.qsl = QtWidgets.QStackedLayout(self.frame)
            self.qsl.addWidget(self.InnerMeasurement)
            self.qsl.addWidget(self.InnerMeasurement)
            self.panel_set = True

        dictPanelShow = {
            "Inner_button": 0,
            "Outer_button": 1
        }
        index = dictPanelShow[self.sender().objectName()]
        self.qsl.setCurrentIndex(index)

        # 設定title
        if index == 0:
            self.PanelNo = 0
            self.ui_InnerMeasurement.labelContent.setText("軸承內環溝徑測量")
        if index == 1:
            self.PanelNo = 1
            self.ui_InnerMeasurement.labelContent.setText("軸承外環溝徑測量")
        self.button_clear()
        pass

    def show_panel_datetime(self):
        dt = datetime.datetime.now()
        self.DateTime.show()
        self.ui_DateTime.dateTimeEdit_start.setDateTime(QtCore.QDateTime(dt.year, dt.month, dt.day, 0, 0, 0))
        self.ui_DateTime.dateTimeEdit_end.setDateTime(QtCore.QDateTime(dt.year, dt.month, dt.day, 23, 59, 59))
        # ---- 定義button訊號發射 ----
        self.ui_DateTime.pushButton_check.clicked.connect(self.show_panel_Report)
        pass

    def show_panel_Report(self):
        dt = datetime.datetime.now()
        date_start = self.ui_DateTime.dateTimeEdit_start.dateTime().toString("yyyyMMddhhmmss")
        date_end = self.ui_DateTime.dateTimeEdit_end.dateTime().toString("yyyyMMddhhmmss")
        self.ui_Report.lineEdit_datetime.setText("%s-%s-%s"%(dt.year, dt.month, dt.day))
        #---- 取得數據與顯示表格資料 ----#
        self.ui_Report.TagName = self.ui_DateTime.comboBox.currentText()
        self.ui_Report.getXMLData(FileFolderPath=self.config.Record['RecodeFolderPath'], date_start=date_start, date_end=date_end)
        if self.ui_Report.data is None:
             QtWidgets.QMessageBox.about(self, "警告", "無法取得數據!\n請確認選取時間範圍")
             self.Report.close()
        else:
            #---- 計算指標 ----#
            self.ui_Report.ReportFolderPath = self.config.Record['ReportFolderPath']
            self.ui_Report.calIndex()
            self.ui_Report.upeateInfomation()
            self.ui_Report.lineEdit_2.setText(self.ui_QRCode.qrdata["機種代號"])
            #---- 顯示視窗 ----#$
            self.ui_Report.showTableData()
            self.Report.show()
            pass
        pass
    
    def QRCodeScan(self):
        self.ui_QRCode.QRCodeText_user.clear()
        self.ui_QRCode.QRCodeText_user_2.clear()
        self.ui_QRCode.QRCodeText_machine.clear()
        self.ui_QRCode.QRCodeText_machine_2.clear()
        self.ui_QRCode.QRCodeText_event.clear()
        self.ui_QRCode.QRCodeText_event_2.clear()
        self.ui_QRCode.qrdata["操作者職號"] = None
        self.ui_QRCode.qrdata["機種代號"] = None
        self.ui_QRCode.qrdata["無效時間區分項目"] = None
        self.QRFlag = True
        self.qr_timer.start(500)
        self.ui_QRCode.QRCodeText_user.setFocus()
        self.QRCode.show()
        pass

    def get_QRCodeInfo(self):
        imgFileName, _ = QtWidgets.QFileDialog.getOpenFileName(None, 'Open File')
        #print(imgFileName)
        # 顯示圖片到label
        self.ui_QRCode.QRCodeImg.setPixmap(QtGui.QPixmap(imgFileName))
        # 圖片擷取QR資訊
        image = Image.open(imgFileName)
        return self.qrcode.getCodeData(self.qrcode.decode(image))

    def get_dictKey(self, listData, key):
        for data in listData:
            #print(data)
            for k, v in data.items():
                if k == key:
                    #print(k, v)
                    return v
        return None

    def get_qr_image_user(self):
        CodeName = "操作者職號"
        context = self.get_QRCodeInfo()
        ret = self.get_dictKey(self.qrcode.QRData[CodeName], context)
        self.ui_QRCode.QRCodeText_user.setText(ret)
        self.ui_QRCode.qrdata[CodeName] = ret
        font = self.ui_QRCode.QRCodeText_user.font()      # lineedit current font
        font.setPointSize(16)                       # change it's size
        self.ui_QRCode.QRCodeText_user.setFont(font)
        self.ui_QRCode.QRCodeText_machine.setFocus()
        pass

    def get_qr_image_machine(self):
        CodeName = "機種代號"
        ret = self.get_dictKey(self.qrcode.QRData[CodeName], self.get_QRCodeInfo())
        self.ui_QRCode.QRCodeText_machine.setText(ret)
        self.ui_QRCode.qrdata[CodeName] = ret
        font = self.ui_QRCode.QRCodeText_machine.font()      # lineedit current font
        font.setPointSize(16)                       # change it's size
        self.ui_QRCode.QRCodeText_machine.setFont(font)
        self.ui_QRCode.QRCodeText_event.setFocus()
        pass

    def get_qr_image_event(self):
        CodeName = "無效時間區分項目"
        ret = self.get_dictKey(self.qrcode.QRData[CodeName], self.get_QRCodeInfo())
        self.ui_QRCode.QRCodeText_event.setText(ret)
        self.ui_QRCode.qrdata[CodeName] = ret
        font = self.ui_QRCode.QRCodeText_event.font()      # lineedit current font
        font.setPointSize(16)                       # change it's size
        self.ui_QRCode.QRCodeText_event.setFont(font)
        pass

    def get_qrcode_data(self):
        if self.ui_QRCode.qrdata is None:
            QtWidgets.QMessageBox.about(None, "警告", "尚未讀取到QR CODE資訊!")
        else:
            self.date = datetime.datetime.now().strftime("%Y:%m:%d %H:%M")
            ret_text = "系統時間：%s\n操作者職號：%s\n機種代號：%s\n無效時間區分項目：%s\n"% \
                        (self.date,
                         self.ui_QRCode.qrdata["操作者職號"],
                         self.ui_QRCode.qrdata["機種代號"],
                         self.ui_QRCode.qrdata["無效時間區分項目"])
            self.ui_InnerMeasurement.textEdit.setText(ret_text)
            pass
        self.ui_QRCode.QRCodeText_user.clear()
        self.ui_QRCode.QRCodeText_user_2.clear()
        self.ui_QRCode.QRCodeText_machine.clear()
        self.ui_QRCode.QRCodeText_machine_2.clear()
        self.ui_QRCode.QRCodeText_event.clear()
        self.ui_QRCode.QRCodeText_event_2.clear()
        self.QRFlag = False
        self.qr_timer.stop()
        self.QRCode.close()

    def show_panel_temp(self):
        self.button_clear()
        # ---- 設置堆疊布局給self.frame ----
        QtWidgets.QMessageBox.about(self, "警告", "功能建置中!")
        pass

    def SizeMeasurementStart(self):
        self.SizeStatus = 1
        self.SizeValueArray = list()
        print("CycleMeasurementStart OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonSize.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        self.ui_InnerMeasurement.pushButtonCycle.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")

    def SizeMeasurementEnd(self):
        self.SizeStatus = 0
        #print(self.SizeValueArray)
        self.MeasurementSize = max(self.SizeValueArray)
        self.MeasurementCycle = max(self.SizeValueArray) - min(self.SizeValueArray)
        self.ui_InnerMeasurement.MeasurementSize.display(self.MeasurementSize)
        self.ui_InnerMeasurement.MeasurementCycle.display(self.MeasurementCycle)
        print("CycleMeasurementEnd OK !".upper())

        ## change sytle
        self.get_measurement_limit_from_panel()
        def change_style_size(context):
            self.ui_InnerMeasurement.pushButtonSize.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
            pass
        def change_style_cycle(context):
            self.ui_InnerMeasurement.pushButtonCycle.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
        if (self.MeasurementSize_lower) <= self.MeasurementSize and (self.MeasurementSize <= self.MeasurementSize_upper):
            change_style_size("background-color: rgb(0, 255, 0);\n")
        else:
            change_style_size("background-color: rgb(255, 0, 0);\n")
        if (self.MeasurementCycle_lower) <= self.MeasurementCycle and (self.MeasurementCycle <= self.MeasurementCycle_upper):
            change_style_cycle("background-color: rgb(0, 255, 0);\n")
        else:
            change_style_cycle("background-color: rgb(255, 0, 0);\n")

    def SizeMeasurementStart2(self):
        self.SizeStatus2 = 1
        print("CycleMeasurementStart2 OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonSize2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        self.ui_InnerMeasurement.pushButtonCycle2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")

    def SizeMeasurementEnd2(self):
        self.SizeStatus2 = 0
        #print(self.SizeValueArray2)
        self.MeasurementSize2 = max(self.SizeValueArray2)
        self.MeasurementCycle2 = max(self.SizeValueArray2) - min(self.SizeValueArray2)
        self.ui_InnerMeasurement.MeasurementSize2.display(self.MeasurementSize2)
        self.ui_InnerMeasurement.MeasurementCycle2.display(self.MeasurementCycle2)
        print("CycleMeasurementEnd2 OK !".upper())

        ## change sytle
        self.get_measurement_limit_from_panel()
        def change_style_size(context):
            self.ui_InnerMeasurement.pushButtonSize2.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
            pass
        def change_style_cycle(context):
            self.ui_InnerMeasurement.pushButtonCycle2.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
        if (self.MeasurementSize_lower) <= self.MeasurementSize2 and (self.MeasurementSize2 <= self.MeasurementSize_upper):
            change_style_size("background-color: rgb(0, 255, 0);\n")
        else:
            change_style_size("background-color: rgb(255, 0, 0);\n")
        if (self.MeasurementCycle_lower <= self.MeasurementCycle2) and (self.MeasurementCycle2 <= self.MeasurementCycle_upper):
            change_style_cycle("background-color: rgb(0, 255, 0);\n")
        else:
            change_style_cycle("background-color: rgb(255, 0, 0);\n")


    def DiffCycleMeasurementStartA(self):
        self.DiffCycleStatusA = 1
        self.DiffCycleValueArrayA = list()
        print("DiffCycleAValueArray OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonDiffCycleA.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        pass

    def DiffCycleMeasurementEndA(self):
        self.DiffCycleStatusA = 0
        #print(self.DiffCycleValueArrayA)
        self.DiffCycleValueA = max(self.DiffCycleValueArrayA)
        print("DiffCycleMeasurementEndA OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonDiffCycleA.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")

    def DiffCycleMeasurementStartB(self):
        self.DiffCycleStatusB = 1
        self.DiffCycleValueArrayB = list()
        print("DiffCycleValueArrayB OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonDiffCycleB.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        pass

    def DiffCycleMeasurementEndB(self):
        self.DiffCycleStatusB = 0
        #print(self.DiffCycleValueArrayB)
        self.DiffCycleValueB = max(self.DiffCycleValueArrayB)
        print("DiffCycleMeasurementEndB OK !".upper())
        ## 計算心差
        self.DiffCycleValue = abs(self.DiffCycleValueA) + abs(self.DiffCycleValueB)   # |A面最大(MAX)| + |B面最大(MAX)|
        self.ui_InnerMeasurement.DiffCycleValue.display(self.DiffCycleValue)

        ## change sytle
        self.get_measurement_limit_from_panel()
        def change_style_size(context):
            self.ui_InnerMeasurement.pushButtonDiffCycle.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
            pass
        def change_style_cycle(context):
            self.ui_InnerMeasurement.pushButtonDiffCycle2.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
        if (self.DiffCycleValue_lower <= self.DiffCycleValue) and (self.DiffCycleValue <= self.DiffCycleValue_upper):
            change_style_size("background-color: rgb(0, 255, 0);\n")
        else:
            change_style_size("background-color: rgb(255, 0, 0);\n")

        self.ui_InnerMeasurement.pushButtonDiffCycleB.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        # self.ui_InnerMeasurement.pushButtonDiffCycle.setStyleSheet("QPushButton {\n"
        #     "background-color: rgb(0, 255, 0);\n"
        #     "border-style: outset;\n"
        #     "border-width: 0.1;\n"
        #     "border-radius: 15;\n"
        #     "border-color: rgb(0, 255, 0);\n"
        #     "}")
        pass

    def DiffCycleMeasurementStartA2(self):
        self.DiffCycleStatusA2 = 1
        self.DiffCycleValueArrayA2 = list()
        print("DiffCycleAValueArray2 OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonDiffCycleA2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        pass

    def DiffCycleMeasurementEndA2(self):
        self.DiffCycleStatusA2 = 0
        #print(self.DiffCycleValueArrayA2)
        self.DiffCycleValueA2 = max(self.DiffCycleValueArrayA2)
        print("DiffCycleMeasurementEndA2 OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonDiffCycleA2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")

    def DiffCycleMeasurementStartB2(self):
        self.DiffCycleStatusB2 = 1
        self.DiffCycleValueArrayB2 = list()
        print("DiffCycleValueArrayB2 OK !".upper())

        ## change sytle
        self.ui_InnerMeasurement.pushButtonDiffCycleB2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(255, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        pass

    def DiffCycleMeasurementEndB2(self):
        self.DiffCycleStatusB2 = 0
        #print(self.DiffCycleValueArrayB2)
        self.DiffCycleValueB2 = max(self.DiffCycleValueArrayB2)
        print("DiffCycleMeasurementEndB2 OK !".upper())
        ## 計算心差
        self.DiffCycleValue2 = abs(self.DiffCycleValueA2) + abs(self.DiffCycleValueB2)   # |A面最大(MAX)| + |B面最大(MAX)|
        self.ui_InnerMeasurement.DiffCycleValue2.display(self.DiffCycleValue2)

        ## change sytle
        self.get_measurement_limit_from_panel()
        def change_style_size(context):
            self.ui_InnerMeasurement.pushButtonDiffCycle2.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
            pass
        def change_style_cycle(context):
            self.ui_InnerMeasurement.pushButtonDiffCycle2.setStyleSheet("QPushButton {\n"
                "%s"
                "border-style: outset;\n"
                "border-width: 0.1;\n"
                "border-radius: 15;\n"
                "border-color: rgb(0, 255, 0);\n"
                "}"%(context))
        if (self.DiffCycleValue_lower <= self.DiffCycleValue2) and (self.DiffCycleValue2 <= self.DiffCycleValue_upper):
            change_style_size("background-color: rgb(0, 255, 0);\n")
        else:
            change_style_size("background-color: rgb(255, 0, 0);\n")

        self.ui_InnerMeasurement.pushButtonDiffCycleB2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
        # self.ui_InnerMeasurement.pushButtonDiffCycle2.setStyleSheet("QPushButton {\n"
        #     "background-color: rgb(0, 255, 0);\n"
        #     "border-style: outset;\n"
        #     "border-width: 0.1;\n"
        #     "border-radius: 15;\n"
        #     "border-color: rgb(0, 255, 0);\n"
        #     "}")
        pass

    def change_button_color(self, btn, rgb="rgb(255, 255, 0)"):
        btn.setStyleSheet("QPushButton {\n"
            "background-color: %s;\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "}"%(rgb))

    # method called by button
    def change_button_style(self):
        print(self.ui_InnerMeasurement.pushButtonInner.isChecked())
        # if button is checked
        if self.ui_InnerMeasurement.pushButtonInner.isChecked():
            # setting background color to light-blue
            #print('True')
            self.ui_InnerMeasurement.pushButtonInner.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            self.ui_InnerMeasurement.lcdNumberInner.display(self.ui_InnerMeasurement.lcdNumberMeasurement.value())
            pass
        # if it is unchecked
        else:
            # set background color back to light-grey
            #print('False')
            self.ui_InnerMeasurement.pushButtonInner.setStyleSheet("QPushButton {\n"
            "background-color: rgb(180, 180, 180);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            self.ui_InnerMeasurement.lcdNumberInner.display(0)
        pass

    def change_button_style2(self):
        print(self.ui_InnerMeasurement.pushButtonDiffCycle.isChecked())
        # if button is checked
        if self.ui_InnerMeasurement.pushButtonDiffCycle.isChecked():
            # setting background color to light-blue
            #print('True')
            self.ui_InnerMeasurement.pushButtonDiffCycle.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            self.ui_InnerMeasurement.lcdNumberDiffCycle.display(self.ui_InnerMeasurement.lcdNumberMeasurement.value())
            pass
        # if it is unchecked
        else:
            # set background color back to light-grey
            #print('False')
            self.ui_InnerMeasurement.pushButtonDiffCycle.setStyleSheet("QPushButton {\n"
            "background-color: rgb(180, 180, 180);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            self.ui_InnerMeasurement.lcdNumberDiffCycle.display(0)
        pass

    def button_clear(self):
        self.btn_state = "Watting"
        self.measurement_localtion = 0
        # 清理溝徑尺寸
        self.MeasurementSize = None
        self.MeasurementSize2 = None
        self.MeasurementCycle = None
        self.DiffCycleValue2 = None
        self.DiffCycleValue = None
        self.MeasurementCycle2 = None
        self.ui_InnerMeasurement.pushButtonSize.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonSize2.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.MeasurementSize.display(0)
        self.ui_InnerMeasurement.MeasurementSize2.display(0)

        # 清理真圓度
        self.ui_InnerMeasurement.pushButtonCycle.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonCycle2.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.MeasurementCycle.display(0)
        self.ui_InnerMeasurement.MeasurementCycle2.display(0)
        self.ui_InnerMeasurement.SizeMaxValue.display(0)
        self.ui_InnerMeasurement.SizeMaxValue2.display(0)
        self.ui_InnerMeasurement.SizeMinValue.display(0)
        self.ui_InnerMeasurement.SizeMinValue2.display(0)

      # 清理心差
        self.ui_InnerMeasurement.pushButtonDiffCycle.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonDiffCycle2.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonDiffCycleA.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonDiffCycleA2.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonDiffCycleB.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.pushButtonDiffCycleB2.setStyleSheet("QPushButton {\n"
        "background-color: rgb(180, 180, 180);\n"
        "border-style: outset;\n"
        "border-width: 0.1;\n"
        "border-radius: 15;\n"
        "border-color: rgb(0, 255, 0);\n"
        "}")
        self.ui_InnerMeasurement.DiffCycleValue.display(0)
        self.ui_InnerMeasurement.DiffCycleValue2.display(0)
        self.ui_InnerMeasurement.DiffCycleMaxValueA.display(0)
        self.ui_InnerMeasurement.DiffCycleMaxValueA2.display(0)
        self.ui_InnerMeasurement.DiffCycleMaxValueB.display(0)
        self.ui_InnerMeasurement.DiffCycleMaxValueB2.display(0)

    def changeMeasurementTool(self):
        print(self.ui_InnerMeasurement.comboBoxMeasurement.currentIndex())
        if self.ui_InnerMeasurement.comboBoxMeasurement.currentIndex() == 0:
            self.sensor.SensorNo = 0    # 定義感測器來源
            self.ui_InnerMeasurement.pushButtonMeasurement1.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            self.ui_InnerMeasurement.pushButtonMeasurement2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(180, 180, 180);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            pass
        elif self.ui_InnerMeasurement.comboBoxMeasurement.currentIndex() == 1:
            self.sensor.SensorNo = 1    # 定義感測器來源
            self.ui_InnerMeasurement.pushButtonMeasurement2.setStyleSheet("QPushButton {\n"
            "background-color: rgb(0, 255, 0);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            self.ui_InnerMeasurement.pushButtonMeasurement1.setStyleSheet("QPushButton {\n"
            "background-color: rgb(180, 180, 180);\n"
            "border-style: outset;\n"
            "border-width: 0.1;\n"
            "border-radius: 15;\n"
            "border-color: rgb(0, 255, 0);\n"
            "}")
            pass
        pass

    def save_record(self):
        ## 取得資料
        try:
            if (self.MeasurementSize is not None or self.MeasurementCycle is not None or self.DiffCycleValue is not None or \
               self.MeasurementSize2 is not None or self.MeasurementCycle2 is not None or self.DiffCycleValue2 is not None):
                if self.date is None:
                    date = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
                else:
                    date = self.date[0:4]+self.date[5:7]+self.date[8:10]+self.date[11:13]+self.date[14:16]+"00"
                self.xml.DateOrderText = date
                self.xml.UserOrderText = self.ui_QRCode.qrdata["操作者職號"]
                self.xml.MachineOrderText = self.ui_QRCode.qrdata["機種代號"]
                self.xml.EventOrderText = self.ui_QRCode.qrdata["無效時間區分項目"]
                self.xml.SizeMeasuremetnOrderText = str(self.MeasurementSize)
                self.xml.CycleMeasuremetnOrderText = str(self.MeasurementCycle)
                self.xml.DiffCycleMeasuremetnOrderText = str(self.DiffCycleValue)
                self.xml.SizeMeasuremetnOrderText2 = str(self.MeasurementSize2)
                self.xml.CycleMeasuremetnOrderText2 = str(self.MeasurementCycle2)
                self.xml.DiffCycleMeasuremetnOrderText2 = str(self.DiffCycleValue2)
                self.xml.產品項目 = self.comboBox_productItems.currentText()
                record_data = self.xml.setXMLContent()

                ## 儲存資料
                file_name = os.path.join(self.config.Record['RecodeFolderPath'], date+".xml")
                f = open(file_name, 'w')
                f.write(record_data)
                f.close()
                QtWidgets.QMessageBox.about(self, "警告", "儲存檔案成功，檔案名稱為：%s"%(date+".xml"))
                pass
            else:
                QtWidgets.QMessageBox.about(self, "警告", "儲存檔案失敗，請至少完成一項測量項目!")
        except:
            QtWidgets.QMessageBox.about(self, "警告", "儲存檔案失敗!")
        pass

    def sensor_zero(self):
        if self.sensor.SensorNo == 0:
            msg='SW,01,001,+000000001\r\n'
            self.sensor.SensorZero(msg)
        elif self.sensor.SensorNo == 1:
            msg='SW,02,001,+000000001\r\n'
            self.sensor.SensorZero(msg)
        pass

    def qr_loop(self):
        ## 取得QR Code 數據
        context_user = self.ui_QRCode.QRCodeText_user.toPlainText().split('\n')[0]
        self.ui_QRCode.get_qr_info_text('操作者職號',
                                        context_user, self.qrcode.QRData['操作者職號'], 
                                        self.ui_QRCode.QRCodeText_user_2,
                                        self.ui_QRCode.QRCodeText_machine)
        context_machine = self.ui_QRCode.QRCodeText_machine.toPlainText().split('\n')[0]
        self.ui_QRCode.get_qr_info_text('機種代號',
                                        context_machine, self.qrcode.QRData['機種代號'], 
                                        self.ui_QRCode.QRCodeText_machine_2,
                                        self.ui_QRCode.QRCodeText_event)
        context_event = self.ui_QRCode.QRCodeText_event.toPlainText().split('\n')[0]
        self.ui_QRCode.get_qr_info_text('無效時間區分項目',
                                        context_event, self.qrcode.QRData['無效時間區分項目'], 
                                        self.ui_QRCode.QRCodeText_event_2)

        # if self.QRFlag:
        #     context_user = self.ui_QRCode.QRCodeText_user.toPlainText().split('\n')[0]
        #     self.ui_QRCode.QRCodeText_user.textChanged.connect(lambda:self.ui_QRCode.get_qr_info_text('操作者職號',
        #                                             context_user, self.qrcode.QRData['操作者職號'], 
        #                                             self.ui_QRCode.QRCodeText_user_2,
        #                                             self.ui_QRCode.QRCodeText_machine))
        #     context_machine = self.ui_QRCode.QRCodeText_machine.toPlainText().split('\n')[0]
        #     self.ui_QRCode.QRCodeText_machine.textChanged.connect(lambda:self.ui_QRCode.get_qr_info_text('機種代號',
        #                                             context_machine, self.qrcode.QRData['機種代號'], 
        #                                             self.ui_QRCode.QRCodeText_machine_2,
        #                                             self.ui_QRCode.QRCodeText_event))
        #     context_event = self.ui_QRCode.QRCodeText_event.toPlainText().split('\n')[0]
        #     self.ui_QRCode.QRCodeText_event.textChanged.connect(lambda:self.ui_QRCode.get_qr_info_text('無效時間區分項目',
        #                                             context_event, self.qrcode.QRData['無效時間區分項目'], 
        #                                             self.ui_QRCode.QRCodeText_event_2,
                                                    # self.ui_QRCode.QRCodeText_event))        
            # pass                 
        pass

    def get_serial_data(self):
        try:
            if self.ser.IS_CONNECTED:                
                data = self.ser.get_serial_data()
                if data is not None:
                    self.SERIAL_DATA = int(data) 
                else:                    
                    self.SERIAL_DATA = 0
                    QtWidgets.QMessageBox.about(self, "警告", "腳踏板訊號斷線，請確認腳踏板連線!")
                    #self.ser_timer.stop()
            pass
        except:
            QtWidgets.QMessageBox.about(self, "警告", "腳踏板訊號斷線，請確認腳踏板連線!")
            self.ser_timer.stop()           

    def signal_state(self, btn_state):
        self.btn_action_one = self.btn_action
        if not self.ser.IS_CONNECTED or not self.ser_timer.isActive():
            self.change_button_color(self.ui_InnerMeasurement.pushButtonMeasurement3, "rgb(180, 180, 180)")
            self.btn_action = self.ui_InnerMeasurement.pushButton_ONOFF.isDown()
            pass
        else:
            self.change_button_color(self.ui_InnerMeasurement.pushButtonMeasurement3, "rgb(0, 255, 0)")
            self.btn_action = self.SERIAL_DATA
            pass
        
        if self.measurement_localtion == -1:
            return btn_state

        if self.btn_action_one == 0 and self.btn_action == 1:
            print("上升訊號")
            btn_state = "Running"
            self.rising.run("上升訊號")
        elif self.btn_action_one == 1 and self.btn_action == 0:
            print("下降訊號")
            btn_state = "Stopping"
            self.falling.run("下降訊號")
        else:
            btn_state = btn_state
        return btn_state

    def change_label_color(self, label, rgb=None):
        label.setStyleSheet("padding: 1px;  \n"
                            "border-style: solid;  \n"
                            "border: 3px solid gray;  \n"
                            "border-radius: 10px;  \n"
                            "border-color: %s; \n"
                            "width:50px;  \n"
                            "background-color: white"%(rgb))

    def measurement_location_process(self, location=None, rising_fun=None, falling_fun=None, lcdnum=None, next_location=-1, condition=False):
        if  self.connect_list[location] == 0:
            self.connect_list[location] = 1
            self.change_label_color(lcdnum, rgb="rgb(0, 255, 0)")
            self.rising.sendmsg.connect(rising_fun)
            self.falling.sendmsg.connect(falling_fun)
            pass
        if condition:       
            self.connect_list[location] = 0
            self.change_label_color(lcdnum, rgb="rgb(255, 255, 255)")
            self.rising.sendmsg.disconnect(rising_fun)
            self.falling.sendmsg.disconnect(falling_fun)                 
            self.measurement_localtion = next_location
            pass
        pass

    def measurement_loacation_state(self):
        if self.measurement_localtion == 0:
            self.measurement_location_process(location=self.measurement_localtion,
                                              rising_fun=self.SizeMeasurementStart,
                                              falling_fun=self.SizeMeasurementEnd, 
                                              lcdnum=self.ui_InnerMeasurement.MeasurementSize,
                                              next_location=1,
                                              condition=self.ui_InnerMeasurement.MeasurementSize.value()!=0 and self.btn_state=="Stopping")
            pass
        if self.measurement_localtion == 1:
            self.measurement_location_process(location=self.measurement_localtion,
                                              rising_fun=self.SizeMeasurementStart2,
                                              falling_fun=self.SizeMeasurementEnd2, 
                                              lcdnum=self.ui_InnerMeasurement.MeasurementSize2,
                                              next_location=2,
                                              condition=self.ui_InnerMeasurement.MeasurementSize2.value()!=0 and self.btn_action==0)  
            pass
        if self.measurement_localtion == 2:
            self.measurement_location_process(location=self.measurement_localtion,
                                              rising_fun=self.DiffCycleMeasurementStartA,
                                              falling_fun=self.DiffCycleMeasurementEndA, 
                                              lcdnum=self.ui_InnerMeasurement.DiffCycleMaxValueA,
                                              next_location=3,
                                              condition=(self.ui_InnerMeasurement.DiffCycleMaxValueA.value()!=0)
                                                         and(self.connect_list[self.measurement_localtion]==1)and(self.btn_action==0))
            pass
        if self.measurement_localtion == 3:
            self.measurement_location_process(location=self.measurement_localtion,
                                              rising_fun=self.DiffCycleMeasurementStartB,
                                              falling_fun=self.DiffCycleMeasurementEndB, 
                                              lcdnum=self.ui_InnerMeasurement.DiffCycleMaxValueB,
                                              next_location=4,
                                              condition=(self.ui_InnerMeasurement.DiffCycleMaxValueB.value()!=0)
                                                         and(self.connect_list[self.measurement_localtion]==1)and(self.btn_action==0))

        if self.measurement_localtion == 4:
            self.measurement_location_process(location=self.measurement_localtion,
                                              rising_fun=self.DiffCycleMeasurementStartA2,
                                              falling_fun=self.DiffCycleMeasurementEndA2, 
                                              lcdnum=self.ui_InnerMeasurement.DiffCycleMaxValueA2,
                                              next_location=5,
                                              condition=(self.ui_InnerMeasurement.DiffCycleMaxValueA2.value()!=0)
                                                         and(self.connect_list[self.measurement_localtion]==1)and(self.btn_action==0))
            pass
        if self.measurement_localtion == 5:
            self.measurement_location_process(location=self.measurement_localtion,
                                              rising_fun=self.DiffCycleMeasurementStartB2,
                                              falling_fun=self.DiffCycleMeasurementEndB2, 
                                              lcdnum=self.ui_InnerMeasurement.DiffCycleMaxValueB2,
                                              next_location=-1,
                                              condition=(self.ui_InnerMeasurement.DiffCycleMaxValueB2.value()!=0)
                                                         and(self.connect_list[self.measurement_localtion]==1)and(self.btn_action==0))
            pass        
        pass


    def main_loop(self):
        ## Resigster
        if not (self.config.CopyRight == 1):
            if not self.LicenseFlag:
                address = GetMAC()
                key = productLicense(address=address, saveFlag=False)
                key_context = readLicense()
                if key == key_context:
                    self.LicenseFlag = True
                    pass
                else:
                    QtWidgets.QMessageBox.about(None, "警告", "您的軟體尚未註冊，請聯繫軟體服務公司!")
                    self.close()
                pass

        ## 取得感測資料
        if self.sensor is not None:
            if self.sensor.clientsock is not None:
                self.value  = self.sensor.getSensorData()['Value'][self.sensor.SensorNo]
            else:
                #self.value = -9999
                self.value = np.random.random()
            self.ui_InnerMeasurement.lcdNumberMeasurement.display(self.value)                                                                             

        ## 取得腳踏板訊號狀態
        self.btn_state = self.signal_state(self.btn_state)

        ## 測量溝徑與真圓度
        if self.SizeStatus == 1:
            self.SizeValueArray.append(self.value)
            self.ui_InnerMeasurement.SizeMaxValue.display(max(self.SizeValueArray))
            self.ui_InnerMeasurement.SizeMinValue.display(min(self.SizeValueArray))
            self.ui_InnerMeasurement.pushButtonCycle
        if self.SizeStatus2 == 1:
            self.SizeValueArray2.append(self.value)
            self.ui_InnerMeasurement.SizeMaxValue2.display(max(self.SizeValueArray2))
            self.ui_InnerMeasurement.SizeMinValue2.display(min(self.SizeValueArray2))
            self.ui_InnerMeasurement.pushButtonCycle2
            pass
        ## 測量心差
        # A面
        if self.DiffCycleStatusA == 1:
            self.DiffCycleValueArrayA.append(self.value)
            self.ui_InnerMeasurement.DiffCycleMaxValueA.display(max(self.DiffCycleValueArrayA))
        if self.DiffCycleStatusA2 == 1:
            self.DiffCycleValueArrayA2.append(self.value)
            self.ui_InnerMeasurement.DiffCycleMaxValueA2.display(max(self.DiffCycleValueArrayA2))
            pass
        # B面
        if self.DiffCycleStatusB == 1:
            self.DiffCycleValueArrayB.append(self.value)
            self.ui_InnerMeasurement.DiffCycleMaxValueB.display(max(self.DiffCycleValueArrayB))
        if self.DiffCycleStatusB2 == 1:
            self.DiffCycleValueArrayB2.append(self.value)
            self.ui_InnerMeasurement.DiffCycleMaxValueB2.display(max(self.DiffCycleValueArrayB2))
            pass
        pass

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    main_window = MainWindow()
    if main_window.ser.IS_CONNECTED:
        main_window.ser_timer.start(80)
    main_window.measurement_items_timer.start(100)
    main_window.timer.start(100)
    main_window.show()
    sys.exit(app.exec_())