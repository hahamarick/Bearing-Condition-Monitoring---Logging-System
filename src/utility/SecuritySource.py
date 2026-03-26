import uuid
import socket
import hashlib 

def GetLocalIPByPrefix(prefix):
    r""" 多網卡情況下，根據前綴獲取IP（Windows 下適用） """
    localIP = ''
    for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
        if ip.startswith(prefix):
            localIP = ip
    
    return localIP    

def GetMAC():
    r""" 針對單網卡 """
    addr = hex(uuid.getnode())[2:].upper()
    return '-'.join(addr[i:i+2] for i in range(0, len(addr), 2))

def PrintNetIfAddr():
    r""" 打印多網卡 mac 和 ip 信息 """
    dic = psutil.net_if_addrs()
    for adapter in dic:
        snicList = dic[adapter]
        mac = '無 mac 地址'
        ipv4 = '無 ipv4 地址'
        ipv6 = '無 ipv6 地址'
        for snic in snicList:
            if snic.family.name in {'AF_LINK', 'AF_PACKET'}:
                mac = snic.address
            elif snic.family.name == 'AF_INET':
                ipv4 = snic.address
            elif snic.family.name == 'AF_INET6':
                ipv6 = snic.address
        print('%s, %s, %s, %s' % (adapter, mac, ipv4, ipv6))

def productLicense(TaxID=str(24650480), address=None, saveFlag=True):
    res = None
    if not isinstance(TaxID, str):
        TaxID = str(TaxID)
    if address is None:
        SecurityText = TaxID
    else:
        SecurityText = TaxID + address.upper()
    #使用encode進行轉換 
    sha1 = hashlib.md5() 
    sha1.update(SecurityText.encode('utf-8')) 
    res = sha1.hexdigest().upper()

    if saveFlag:
        f = open('license.txt', 'w')
        f.write(res.upper())
        f.close()
    return res

def readLicense():
    try:
        f = open('license.txt', 'r')
        lines = f.read()
        f.close()
        return lines
    except:
        return None

def main():
    GetLocalIPByPrefix()

if __name__ == "__main__":
    # address = GetMAC()
    # key = productLicense(address=address)
    # print(key)

    key_context = readLicense()
    print(key_context)