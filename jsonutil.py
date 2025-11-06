import json
import os
class BaseJson:
    @staticmethod
    def readJson(file):
        if not os.path.exists(file):
            return []
        with open(file,mode='r',encoding='utf-8') as f:
            return json.load(f)
    @staticmethod
    def appendToJson(dicts,file):
        data = BaseJson.readJson(file)
        if type(dicts) is list:
            data.extend(dicts)
        elif type(dicts) is dict:
            data.append(dicts)
        else:
            print(str(dicts)+'is not dict or list!!!')
        with open(file, mode='w+') as f:
            json.dump(data, f)
    @staticmethod
    def saveToJson(data,file):
        with open(file, mode='w+') as f:
            json.dump(data, f)