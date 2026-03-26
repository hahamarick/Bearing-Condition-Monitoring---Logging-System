from utility.Logger import Logger
from utility.Util import Util
import sqlite3
import os
import pandas as pd
import numpy as np

class SQLiteSource(object):
    sqlsource = None
    def initial(self, DBFilePath, DBFileName):
        self.logger = Logger.logger.logger    
        self.DBFilePath = DBFilePath
        self.DBFileName = DBFileName                
        self.db = None        

    def __init__(self, SQLiteconfig):
        return self.initial(SQLiteconfig['DBFilePath'], SQLiteconfig['DBFileName'])

    def connect(self):
        if self.db is not None:
            self.db.close()        
        try:
            self.db = sqlite3.connect(os.path.join(self.DBFilePath, self.DBFileName))                
        except:
            self.logger.error("connect to sqlite error:".upper())
            if self.db is not None:
                self.db.close()
            self.db = None
    
    def disconnect(self):
        if self.db is not None:
            self.db.rollback()
            self.db.close()
            self.db = None        

    def getDataFromSQL(self, tags, tablename, whereStatement = None):
        self.connect()
        if self.db is None:
            self.logger.error("sql does not connect".upper())
            return None
        reslist = []

        tags = Util.convertListToStr(['\"%s\"' % tag for tag in tags])
        if whereStatement is None or len(whereStatement) <= 1:
            selectSyntax = "SELECT %s FROM %s" % (tags, tablename)    
        else:            
             #whereStatement = whereStatement.replace("`","")
            selectSyntax = "SELECT %s FROM %s WHERE %s" % (tags, tablename, whereStatement)
        self.logger.info ("read SQL:" + selectSyntax)
        cursor = self.db.cursor()
        try:
            cursor.execute(selectSyntax)
            records = cursor.fetchall()            
            for row in records:                
                reslist.append(row)
            cursor.close()
        except:
            self.logger.error("read from mysql error:")
        self.disconnect()    
        return reslist

    def getDataFrameFromSQL(self, tags, tablename, whereStatement = None):
        rows = self.getDataFromSQL(tags, tablename, whereStatement)
        if (rows == None):
            return pd.DataFrame()
        else:
            return pd.DataFrame([list(row) for row in rows],columns=tags)

    def writeToSQL(self, tagValuePairsis, tablename):
        self.connect()
        if self.db is None:
            self.logger.error("sql does not connect".upper())
            return None
        insertSyntaxs = []
        firstinsert = True
        for tagValuePairsi in tagValuePairsis:
            tags = []
            values = []     
            for k,v in tagValuePairsi:                               
                tags.append("\"%s\"" % k)
                values.append("\"%s\"" % str(v))
            tags = Util.convertListToStr(tags, ",")
            values = Util.convertListToStr(values, ",")     
            insertSyntax = "INSERT  INTO %s (%s) VALUES (%s)" %(tablename, tags, values)
            if firstinsert:            
                insertSyntaxs.append(insertSyntax)
                firstinsert = False
            else:
                insertSyntaxs.append("(%s)" %(values))                
        insertSyntaxs = ','.join(insertSyntaxs)
        self.logger.info ("write data to SQL:".upper() + insertSyntaxs)
        cursor = self.db.cursor()
        try:
            cursor.execute(insertSyntaxs)
            self.db.commit()
        except:
            self.logger.error("write data to sql error:".upper())
        self.disconnect()    
        return insertSyntax

    def __compseColumValuePairs(self, df):
        if (df is None or len(df) == 0):
            return None
        tagValuePairsisList = []
        for i in range(len(df)):
            tagValuePairsis = []
            for col, v in zip(df.columns, df.values[i]):
                if isinstance(v, np.ndarray):
                    tagValuePairsis.append(col,Util.convert1DNumpyToStr(v))
                else: 
                    tagValuePairsis.append((col,v))
            tagValuePairsisList.append(tagValuePairsis)
        return tagValuePairsisList        
    
    def writeToSQLFromDataFrame(self, df, tablename, columns=None):
        tagValuePairsis = self.__compseColumValuePairs(df)
        return self.writeToSQL(tagValuePairsis, tablename)

    def updateToSQLFromDataFrame(self, df, tablename, whereStatementArray):
        tagValuePairsis = self.__compseColumValuePairs(df)

        self.connect()
        if self.db is None:
            self.logger.error("sql does not connect".upper())
            return None
        if len(tagValuePairsis) == 0:
            self.logger.warning("no data is update!".upper())
            return None
        #if len(tagValuePairsis) != len(whereStatementArray):
        #    self.logger.error("length of where statements is not same as tagvalue pairs".upper())
        #    return None       

        def __tagValuePairToUpdateValue(tagValuePair):
            updateValues = []            
            for j in range(len(tagValuePair)):
                updateValues.append("\"%s\"=\"%s\""%(tagValuePair[j][0], tagValuePair[j][1]))                
            return  Util.convertListToStr(updateValues)

        for i in range(len(tagValuePairsis)): 
            updateValues = __tagValuePairToUpdateValue(tagValuePairsis[i])
            if whereStatementArray is None:
                updateSyntax = "UPDATE %s SET %s" %(tablename, updateValues)
            else:
                updateSyntax = "UPDATE %s SET %s WHERE %s" %(tablename, updateValues, whereStatementArray[i])
            cursor = self.db.cursor()
            try:
                cursor.execute(updateSyntax)
                self.db.commit()
            except:
                self.logger.error("update data to sql error:".upper())

        self.disconnect()           
        return updateSyntax

if __name__ == "__main__":
    from Configure import Configure  
    config = Configure(XmlFileName=r'config.xml')

    SQLite = SQLiteSource(config.SQLite)
    SQLite.connect()

    # get data from SQLite
    if True:
        tags = ["DeviceSystemID", "Active", "Caption", "DeviceType"]
        tablename = "Device"
        whereStatement = "Active = 1"
        res = SQLite.getDataFrameFromSQL(tags, tablename, whereStatement)
        print(res)

    # write data to SQLite
    if False:
        tablename = "Device"                
        df = pd.DataFrame([{'Active':1, 'Caption':"test1"}])
        df = pd.DataFrame([{'Active':1, 'Caption':"test1"}, {'Active':1, 'Caption':"test10"}])        
        tagValuePairsis = SQLite.writeToSQLFromDataFrame(df, tablename)                
        #tagValuePairsis = [[('Active', 1),('Caption', "test1")]]
        #SQLite.writeToSQL(tagValuePairsis, tablename)
    
    # update data to SQLite
    if False:
        tablename = "Device"
        df = pd.DataFrame([{"Active":10, "Caption":"test111"},  {'Active':20, 'Caption':"test222"}])
        whereStatementArray = ["DeviceSystemID=1", "DeviceSystemID=2"]
        SQLite.updateToSQLFromDataFrame(df, whereStatemenetArray, tablename)