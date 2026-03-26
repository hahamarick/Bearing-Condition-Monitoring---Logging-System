from PIL import Image, ImageEnhance
import pyzbar.pyzbar as pyzbar
import csv

class QRCodeSource(object):
    def __init__(self) -> None:
        self.QRData = self.getQRCodeInformation(FilePath=r'QRCodeInfo.csv')
        pass

    def getQRCodeInformation(self, FilePath):
        dictResult = dict()
        with open(FilePath, newline='') as csvfile:
            rows = csv.DictReader(csvfile)
            labels = rows.fieldnames        
            listResult1 = []
            listResult2 = []
            listResult3 = []
            for row in rows:                
                if row[labels[0]] != "":
                    listResult1.append({row[labels[0]]: row[labels[1]]})
                if row[labels[2]] != "":
                    listResult2.append({row[labels[2]]: row[labels[3]]})
                if row[labels[4]] != "":
                    listResult3.append({row[labels[4]]: row[labels[5]]})
            dictResult.update({labels[0]: listResult1})
            dictResult.update({labels[2]: listResult2})
            dictResult.update({labels[4]: listResult3})
            #print(dictResult)
        return dictResult

    def ImageProcess(self, image):
        image = ImageEnhance.Brightness(image).enhance(2.0)   #增加亮度
        image = ImageEnhance.Sharpness(image).enhance(17.0)   #銳利化
        image = ImageEnhance.Contrast(image).enhance(4.0)     #增加對比度
        pass

    def decode(self, image):
        if image is None:
            print("decode qr code failure!".upper())
            return None
        return pyzbar.decode(image)

    def getCodeData(self, barcode):
        if barcode is None:
            print("It's no QR code data!".upper())
            return None
        return barcode[-1].data.decode("utf-8")

if __name__ == "__main__":
    qrcode = QRCodeSource()
    FilePath = r"G:\立霸程式備份\立霸\QRCodeInfo.csv"
    result = qrcode.getQRCodeInformation(FilePath)

        # for row in rows:
        #     ret = row['操作者職號內容']
        #     if not ret == "":                
        #         print(row['操作者職號內容'])

    # rows.fieldnames[0f]


    # with open(FilePath, newline='') as csvfile:
    # # 讀取 CSV 檔案內容
    #     rows = csv.reader(csvfile)
    #     # 以迴圈輸出每一列
    #     for row in rows:
    #         print(row)


    # barcode = QRCodeSource()
    # imgFileName = r"G:\立霸程式備份\立霸\QR code\test4.png"
    # image = Image.open(imgFileName)
    # print(barcode.getCodeData(barcode.decode(image)))


    # barcodes = barcode.decode(image)
    # for barcode in barcodes:
    #     barcodeData = barcode.data.decode("utf-8")
    #     print(barcodeData)
    # pass




# img = Image.open(image)

# img = ImageEnhance.Brightness(img).enhance(2.0)#增加亮度

# img = ImageEnhance.Sharpness(img).enhance(17.0)#銳利化

# img = ImageEnhance.Contrast(img).enhance(4.0)#增加對比度

# img = img.convert('L')#灰度化

# img.show()

# barcodes = pyzbar.decode(img)

# for barcode in barcodes:
#     barcodeData = barcode.data.decode("utf-8")
#     print(barcodeData)