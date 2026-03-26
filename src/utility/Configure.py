import xml.etree.ElementTree as ET
import datetime

class Configure(object):
    @staticmethod
    def getRootContent(RootName, XmlFileName=r'../config.xml'):
        tree = ET.parse(XmlFileName)
        root = tree.getroot()
        result = root.find(RootName)
        return result

    def __init__(self, XmlFileName=r'../config.xml'):
        ## xmlFileName
        self.XmlFileName = XmlFileName

        ## Sensor Connection
        RootContent = self.getRootContent('SensorConnection', XmlFileName)
        self.SensorConnection = {
            'Host': RootContent.find('Host').text,
            'Port': RootContent.find('Port').text,
            'Timeout': RootContent.find('Timeout').text
            }

        ## Record
        RootContent = self.getRootContent('Record', XmlFileName)
        self.Record = {
            'RecodeFolderPath': RootContent.find('RecodeFolderPath').text,
            'ReportFolderPath': RootContent.find('ReportFolderPath').text
            }
        
        ## 腳踏板連線資訊
        RootContent = self.getRootContent('腳踏板連線資訊', XmlFileName)
        self.COM = RootContent.find('COM').text
        ## Measurement             
        RootContent = self.getRootContent('Measurement', XmlFileName)
        self.溝竟尺寸上限 = float(RootContent.find('溝竟尺寸上限').text)
        self.溝竟尺寸下限 = float(RootContent.find('溝竟尺寸下限').text)
        self.真圓度上限 = float(RootContent.find('真圓度上限').text)
        self.真圓度下限 = float(RootContent.find('真圓度下限').text)
        self.心差上限 = float(RootContent.find('心差上限').text)
        self.心差下限 = float(RootContent.find('心差下限').text)

        ## System             
        RootContent = self.getRootContent('System', XmlFileName)        
        self.TestFlag = int(RootContent.find('TestFlag').text)
        try:
            self.CopyRight = int(RootContent.find('CopyRight').text)
        except:
            self.CopyRight = int(0)

if __name__ == "__main__":
    from Configure import Configure  
    config = Configure(XmlFileName=r'config.xml')
    print(config)