from fileinput import filename
import xml.etree.ElementTree as ET
import os 

class XMLSource(object):
    def __init__(self) -> None:
        self.DateOrderText = '2022-06-18 17:35:00'
        self.UserOrderText = 'xxxxxxxx'
        self.MachineOrderText = 'bbbbbbbbbb'
        self.EventOrderText = 'xxxxxxxxxxxxx'
        self.ItemOrderText = '深溝軸承'
        self.SizeMeasuremetnOrderText = '13.5'
        self.CycleMeasuremetnOrderText = '10.5'
        self.DiffCycleMeasuremetnOrderText = '0.135'
        self.SizeMeasuremetnOrderText2 = '13.5'
        self.CycleMeasuremetnOrderText2 = '10.5'
        self.DiffCycleMeasuremetnOrderText2 = '0.135'        
        self.產品項目 = None
        pass
    
    def setXMLContent(self):
        # 主節點
        ResultOrder = ET.Element('感測資訊')
        # 新增系統時間節點
        DateOrder = ET.SubElement(ResultOrder, '系統時間')
        DateOrder.text = self.DateOrderText
        # 新增操作者職號節點
        UserOrder = ET.SubElement(ResultOrder, '操作者職號') 
        UserOrder.text = self.UserOrderText
        # 新增機種代號節點
        MachineOrder = ET.SubElement(ResultOrder, '機種代號')
        MachineOrder.text = self.MachineOrderText
        # 新增無效時間區分項目節點
        EventOrder = ET.SubElement(ResultOrder, '無效時間區分項目')
        EventOrder.text = self.EventOrderText
        # 新增測量品項
        ItemOrder = ET.SubElement(ResultOrder, '測量項目')
        ItemOrder.text = self.ItemOrderText 
        # 新增產品項目節點
        ProductItems = ET.SubElement(ResultOrder, '產品項目')
        ProductItems.text = self.產品項目
        # 新增測量記錄節點
        MeasurementOrder = ET.SubElement(ResultOrder, '測量數據')
        # 新增溝徑節點
        SizeOrder = ET.SubElement(MeasurementOrder, '溝徑_1') 
        SizeMeasuremetnOrder = ET.SubElement(SizeOrder, '測量值')
        SizeMeasuremetnOrder.text = self.SizeMeasuremetnOrderText 
        SizeOrder2 = ET.SubElement(MeasurementOrder, '溝徑_2') 
        SizeMeasuremetnOrder2 = ET.SubElement(SizeOrder2, '測量值')
        SizeMeasuremetnOrder2.text = self.SizeMeasuremetnOrderText2

        # 新增真圓度節點
        CycleOrder = ET.SubElement(MeasurementOrder, '真圓度_1') 
        CycleMeasuremetnOrder = ET.SubElement(CycleOrder, '測量值')
        CycleMeasuremetnOrder.text = self.CycleMeasuremetnOrderText
        CycleOrder2 = ET.SubElement(MeasurementOrder, '真圓度_2') 
        CycleMeasuremetnOrder2 = ET.SubElement(CycleOrder2, '測量值')
        CycleMeasuremetnOrder2.text = self.CycleMeasuremetnOrderText2        

        # 新增心差節點
        DiffCycleOrder = ET.SubElement(MeasurementOrder, '心差_1') 
        DiffCycleMeasuremetnOrder = ET.SubElement(DiffCycleOrder, '測量值')
        DiffCycleMeasuremetnOrder.text = self.DiffCycleMeasuremetnOrderText
        DiffCycleOrder2 = ET.SubElement(MeasurementOrder, '心差_2') 
        DiffCycleMeasuremetnOrder2 = ET.SubElement(DiffCycleOrder2, '測量值')
        DiffCycleMeasuremetnOrder2.text = self.DiffCycleMeasuremetnOrderText2        
    
        # 輸出 XML 原始資料
        ET.ProcessingInstruction("xml", 'version="1.0"')
        return ET.tostring(ResultOrder, encoding='utf-8', method='xml').decode('utf-8')

    def getAllFilesnames(self, FileFolderPath):
        if FileFolderPath is None:
            print("It's no File Folder!".upper())
            return None
        FileNames = os.listdir(FileFolderPath) 
        FileNames.sort()
        return [os.path.join(FileFolderPath, f) for f in FileNames if os.path.isfile(os.path.join(FileFolderPath, f))]

    def readXMLFile(self, XmlFileName):
        if False:
            tree = ET.parse(XmlFileName)
            root = tree.getroot()
        else:
            f = open(XmlFileName)
            xml_text = f.read()
            f.close()
            root = ET.fromstring(xml_text)             
        return root

    def getXMLData(self, root, RootNameList=['B', 'b1']):
        for i in range(len(RootNameList)):
            if i == 0:
                tree = root.find(RootNameList[i])
            else:
                tree = tree.find(RootNameList[i])
        return tree.text

    def getAllXMLData(self, FileFolderPath=None, date_start=None, date_end=None):
        if FileFolderPath is None:
            #print("FileFolderPath is None!".upper())
            return None
        FileNames = self.getAllFilesnames(FileFolderPath)
        if len(FileNames) < 1:
            return None
        測量時間 = []    
        測量數據_溝徑_1_測量值 = []
        測量數據_溝徑_2_測量值 = []
        測量數據_真圓度_1_測量值 = []
        測量數據_真圓度_2_測量值 = []
        測量數據_心差_1_測量值 = []
        測量數據_心差_2_測量值 = []          
        data_flag = False      
        for FileName in FileNames:
            date = FileName.split('\\')[-1].split('.')[0]
            if (int(date_start) <= int(date)) and (int(date) <= int(date_end)):
                root = self.readXMLFile(FileName)
                測量時間.append(self.getXMLData(root, RootNameList=['系統時間']))
                測量數據_溝徑_1_測量值.append(self.getXMLData(root, RootNameList=['測量數據', '溝徑_1', '測量值']))
                測量數據_溝徑_2_測量值.append(self.getXMLData(root, RootNameList=['測量數據', '溝徑_2', '測量值']))
                測量數據_真圓度_1_測量值.append(self.getXMLData(root, RootNameList=['測量數據', '真圓度_1', '測量值']))
                測量數據_真圓度_2_測量值.append(self.getXMLData(root, RootNameList=['測量數據', '真圓度_2', '測量值']))
                測量數據_心差_1_測量值.append(self.getXMLData(root, RootNameList=['測量數據', '心差_1', '測量值']))
                測量數據_心差_2_測量值.append(self.getXMLData(root, RootNameList=['測量數據', '心差_1', '測量值']))
                data_flag = True
                pass
            pass    
        if not data_flag:
            print("選擇的日期期間並無紀錄檔案!".upper())
            return None
        result = dict()
        result.update({"測量時間": 測量時間})
        result.update({"測量數據_溝徑_1_測量值": 測量數據_溝徑_1_測量值})
        result.update({"測量數據_溝徑_2_測量值": 測量數據_溝徑_2_測量值})
        result.update({"測量數據_真圓度_1_測量值": 測量數據_真圓度_1_測量值})                
        result.update({"測量數據_真圓度_2_測量值": 測量數據_真圓度_2_測量值}) 
        result.update({"測量數據_心差_1_測量值": 測量數據_心差_1_測量值})
        result.update({"測量數據_心差_2_測量值": 測量數據_心差_2_測量值})                       
        return result


if __name__ == '__main__':
    FileFolderPath = r"G:\立霸程式備份\立霸\record"
    xml = XMLSource()
    result = xml.getAllXMLData(FileFolderPath)
    print(result)


    # 紀錄日期 = []
    # 溝徑測量值 = []
    # for FileName in FileNames:
    #     print(FileName)
    #     root = xml.readXMLFile(FileName)
    #     紀錄日期.append(xml.getXMLData(root, RootNameList=['紀錄日期']))
    #     溝徑測量值.append(xml.getXMLData(root, RootNameList=['測量數據', '溝徑', '測量值']))
    #     pass

    # print(紀錄日期)
    # print(溝徑測量值)

    ## XML 內容 
    # <orders>
    # 	<order new="yes">My Order 1</order>
    # 	<order new="no">My Order 2</order>
    # </orders>

# import xml.dom.minidom
# #create empty root
# doc = xml.dom.minidom.Document() 
# #create root node
# root = doc.createElement('annotation')
# doc.appendChild(root)

# nodeFolder = doc.createElement('folder')
# #nodeFolder.appendChild(doc.createTextNode(folder))

# root.appendChild(nodeFolder)

# f_n = "file_name.xml"
# fp = open(f_n, 'w')
# doc.writexml(fp, indent='agc\t', addindent='edf\t', newl='dfdfdf\n',
#                                         encoding="utf-8")