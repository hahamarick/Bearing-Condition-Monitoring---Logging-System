import os

class FileSource(object):
    def __init__(self) -> None:
        pass



if __name__ == "__main__":
    FileFolderPath = r"G:\立霸程式備份\立霸\record"
    filesource = FileSource()
    ret = filesource.getAllFilesnames(FileFolderPath)
    print(ret)
    pass