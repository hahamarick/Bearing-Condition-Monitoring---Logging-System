from msilib.schema import File
from re import L
from PyQt5 import QtWidgets, QtGui
from ui.Ui_InnerMeasurement import Ui_InnerMeasurement
from ui.Ui_QRCode2 import Ui_Form as QRCode
from ui.Ui_Datetime import Ui_Form as DateTime
from ui.Ui_Report import Ui_Form as Report
from utility.XMLSource import XMLSource
from utility.QRCodeSource import QRCodeSource
import numpy as np
import datetime
import os

def show_panel_temp():
    QtWidgets.QMessageBox.about(None, "警告", "功能建置中!")

class InnerMeasurement(Ui_InnerMeasurement):
    def __init__(self, main_window):    
        self.setupUi(main_window)   
        pass

class QRCode(QRCode):
    def __init__(self, main_window):    
        self.setupUi(main_window)       
        #---- 定義button訊號發射 ----#
        self.qrdata = {
            "操作者職號": None,
            "機種代號": None,
            "無效時間區分項目": None
        }
        pass

    def set_focus(self):
        self.QRCodeText_machine.setFocus()
        pass

    def get_dictKey(self, listData, key):
        for data in listData:
            #print(data)
            for k, v in data.items():
                if k == key:
                    #print(k, v) 
                    return v
        return None

    def get_qr_info_text(self, column, context, qrdata, objEditLine, objEditLine2=None):
        result = self.get_dictKey(qrdata, context)
        if result is not None:
            self.qrdata[column] = result
            objEditLine.setText(result)
            if objEditLine2 is not None:
                objEditLine2.setFocus()
            pass
        else:
            objEditLine.setText(None)
        pass

class DateTime(DateTime):
    def __init__(self, main_window):
        self.setupUi(main_window)
        self.TagNames = None
        self.XMLData = None
        self.data = None
        pass

class Report(Report):
    def __init__(self, main_window):
        self.setupUi(main_window)
        self.FileFolderPath = None
        self.xml = XMLSource()
        self.XMLData = None
        self.data = None
        self.TagName = None
        self.ReportFolderPath = None
        #---- 定義button訊號發射 ----#
        self.pushButton_graph.clicked.connect(self.showGraph)
        self.pushButton_saveReport.clicked.connect(self.saveParameters)
        #---- Report 變數 ----#
        self.Line = None
        self.機種 = None
        self.機號 = None
        self.型號 = None
        self.日期 = None
        self.砂輪尺寸 = None
        self.規格中心 = None
        self.砂輪品牌 = None
        self.Skip = None
        self.補正量 = None
        self.CT = None
        self.全距 = None
        self.平均值 = None
        self.標準差 = None
        self.精密度 = None
        self.準確度 = None
        self.CPK = None
        self.MAX = None
        self.Min = None
        self.表面粗度_修整前_1 = None
        self.表面粗度_修整後_1 = None
        self.表面粗度_修整前_2 = None
        self.表面粗度_修整後_2 = None 
        self.曲率形狀_修整前_1 = None
        self.曲率形狀_修整後_1 = None
        self.曲率形狀_修整前_2 = None
        self.曲率形狀_修整後_2 = None   
        self.真圓度_修整前_1 = None
        self.真圓度_修整後_1 = None
        self.真圓度_修整前_2 = None
        self.真圓度_修整後_2 = None
        self.修整數 = None

    def showTableData(self):
        self.report_table.clear()
        if self.XMLData is None:
            QtWidgets.QMessageBox.about(None, "", "讀取XML檔案數據失敗!")
            pass
        columns = 10
        for k in range(self.data.shape[0]):
            self.report_table.setItem(int(k/columns), int(k%columns), QtWidgets.QTableWidgetItem(str(self.data[k])))
            if self.data[k] < (self.平均值 - 3*self.標準差) or self.data[k] > (self.平均值 + 3*self.標準差):
                self.report_table.item(int(k/columns), int(k%columns)).setForeground(QtGui.QColor(255,0,0))
            pass
        self.report_table.setShowGrid(True)
        pass
        
    def getXMLData(self, FileFolderPath=None, date_start=None, date_end=None):
        if not FileFolderPath is None:
            self.FileFolderPath = FileFolderPath
            self.XMLData = None
            pass
        else:
            if self.TagName is None:
                QtWidgets.QMessageBox.about(None, "警告", "尚未指定讀取指標!")
                pass
            pass
        self.XMLData = self.xml.getAllXMLData(self.FileFolderPath, date_start, date_end)
        if self.XMLData is None:
            self.date = None
            self.data = None
        else:
            self.date = self.XMLData['測量時間']
            self.data = self.XMLData[self.TagName]
            ## delete None
            new_date = []
            new_data = []
            for i in range(len(self.data)):
                if not(self.data[i] == 'None'):
                    new_date.append(datetime.datetime(year=int(self.date[i][0:4]),
                                                      month=int(self.date[i][4:6]), 
                                                      day=int(self.date[i][6:8]),
                                                      hour=int(self.date[i][8:10]),
                                                      minute=int(self.date[i][10:12]),
                                                      second=int(self.date[i][12:14])))
                    new_data.append(float(self.data[i]))
                    pass
                pass    
            self.date = np.array(new_date)
            self.data = np.array(new_data, dtype=np.float32)
        #print(self.XMLData)
        #print(TagName, self.data)
        pass

    def calIndex(self):
        if self.XMLData is None:
            QtWidgets.QMessageBox.about(None, "警告", "讀取XML檔案數據失敗!")
            pass
        self.平均值 = np.mean(self.data)
        self.標準差 = np.std(self.data, ddof=1)

    def upeateInfomation(self):
        self.lineEdit_8.setText(str(self.平均值))
        self.lineEdit_9.setText(str(self.標準差))
        self.lineEdit_16.setText(str(np.max(self.data)))
        self.lineEdit_17.setText(str(np.min(self.data)))
        pass

    def showGraph(self):
        if int(self.lineEdit_55.text()) < 1:
            QtWidgets.QMessageBox.about(None, "錯誤", "修整數需大於或等於1")
            return 
        if int(self.lineEdit_55.text()) > len(self.data):
            QtWidgets.QMessageBox.about(None, "警告", "資料筆數小於修整數")
        
        self.data = np.array(self.data)
        self.平均值 = np.float(self.平均值)
        self.標準差 = np.float(self.標準差)
        import matplotlib.pyplot as plt
        plt.figure()
        plt.plot(self.date, self.data, label='data')
        ## 繪製修整數點
        idx = []
        for i in range(0, self.data.shape[0]):
            if i!=0 and i % int(self.lineEdit_55.text()) == 0:
                idx.append(i)
        plt.scatter(self.date[idx], self.data[idx], label='Point', marker="o", color='r')
        ## 繪製上、下界線
        plt.plot(self.date, np.ones(self.data.shape[0])*self.平均值-3*self.標準差, 'r--', label='LCL')
        plt.plot(self.date, np.ones(self.data.shape[0])*self.平均值+3*self.標準差, 'r-.', label='UCL')
        plt.legend(loc="upper right")
        plt.show()

    def saveParameters(self, TagName=None):
        self.Line = self.lineEdit.text()
        self.機種 = self.lineEdit_2.text()
        self.機號 = self.lineEdit_3.text()
        self.型號 = self.lineEdit_5.text()
        self.日期 = self.lineEdit_datetime.text()
        self.砂輪尺寸 = self.lineEdit_12.text()
        self.規格中心 = self.lineEdit_13.text()
        self.砂輪品牌 = self.lineEdit_14.text()
        self.Skip = self.lineEdit_19.text()
        self.補正量 = self.lineEdit_21.text()
        self.CT = self.lineEdit_22.text()
        self.全距 = self.lineEdit_7.text()
        self.平均值 = self.lineEdit_8.text()
        self.標準差 = self.lineEdit_9.text()
        self.精密度 = self.lineEdit_10.text()
        self.準確度 = self.lineEdit_11.text()
        self.CPK = self.lineEdit_15.text()
        self.MAX = self.lineEdit_16.text()
        self.Min = self.lineEdit_17.text()
        self.表面粗度_修整前_1 = self.lineEdit_48.text()
        self.表面粗度_修整後_1 = self.lineEdit_49.text()
        self.表面粗度_修整前_2 = self.lineEdit_53.text()
        self.表面粗度_修整後_2 = self.lineEdit_43.text() 
        self.曲率形狀_修整前_1 = self.lineEdit_50.text()
        self.曲率形狀_修整後_1 = self.lineEdit_51.text()
        self.曲率形狀_修整前_2 = self.lineEdit_54.text()
        self.曲率形狀_修整後_2 = self.lineEdit_44.text()   
        self.真圓度_修整前_1 = self.lineEdit_47.text()
        self.真圓度_修整後_1 = self.lineEdit_46.text()
        self.真圓度_修整前_2 = self.lineEdit_45.text()
        self.真圓度_修整後_2 = self.lineEdit_52.text()  
        self.修整數 = self.lineEdit_55.text()      
        
        result = {
        "Line" : self.lineEdit.text(),
        "機種" : self.lineEdit_2.text(),
        "機號" : self.lineEdit_3.text(),
        "型號" : self.lineEdit_5.text(),
        "日期" : self.lineEdit_datetime.text(),
        "砂輪尺寸" : self.lineEdit_12.text(),
        "規格中心" : self.lineEdit_13.text(),
        "砂輪品牌" : self.lineEdit_14.text(),
        "Skip" : self.lineEdit_19.text(),
        "補正量" : self.lineEdit_21.text(),
        "CT" : self.lineEdit_22.text(),
        "全距" : self.lineEdit_7.text(),
        "平均值" : self.lineEdit_8.text(),
        "標準差" : self.lineEdit_9.text(),
        "精密度" : self.lineEdit_10.text(),
        "準確度" : self.lineEdit_11.text(),
        "CPK" : self.lineEdit_15.text(),
        "MAX" : self.lineEdit_16.text(),
        "Min" : self.lineEdit_17.text(),
        "表面粗度_修整前_1" : self.lineEdit_48.text(),
        "表面粗度_修整後_1" : self.lineEdit_49.text(),
        "表面粗度_修整前_2" : self.lineEdit_53.text(),
        "表面粗度_修整後_2" : self.lineEdit_43.text(),
        "曲率形狀_修整前_1" : self.lineEdit_50.text(),
        "曲率形狀_修整後_1" : self.lineEdit_51.text(),
        "曲率形狀_修整前_2" : self.lineEdit_54.text(),
        "曲率形狀_修整後_2" : self.lineEdit_44.text(),  
        "真圓度_修整前_1" : self.lineEdit_47.text(),
        "真圓度_修整後_1" : self.lineEdit_46.text(),
        "真圓度_修整前_2" : self.lineEdit_45.text(),
        "真圓度_修整後_2" : self.lineEdit_52.text(),
        "修整數"          : self.lineEdit_55.text(),
        "TagName": self.TagName, 
        "data": self.data.tolist()}
        #print(result)
        ## 儲存資料
        date = datetime.datetime.now().strftime("%Y%m%d")
        file_name = os.path.join(self.ReportFolderPath, "Report_"+date+".txt")
        f = open(file_name, 'w', encoding='utf-8')
        f.write('{}'.format(result))
        f.close()
        QtWidgets.QMessageBox.about(None, "警告", "儲存報告成功，檔案名稱為：%s"%("Report_"+date+".txt"))
        pass


if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui_panel_one = DateTime(main_window)
    main_window.show()
    sys.exit(app.exec_())