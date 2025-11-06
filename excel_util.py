from openpyxl import load_workbook,Workbook
class ExcelUtil:
   @staticmethod
   def readDict(file):
       wb = load_workbook(file)
       sheet = wb.active
       header = [x.value for x in sheet[1]]
       wb_rows_values = sheet.values
       lst = []
       row_index = 0
       for row in wb_rows_values:
           row_index += 1
           if row_index == 1:
               continue

           col_index = 0
           row_data = {}
           for v in row:
               row_data[header[col_index]] = v
               col_index += 1
               lst.append(row_data)
           return lst
   @staticmethod
   def rowToExcel(dataList,file):
       wb = Workbook()
       sheet = wb.active
       sheet.append(dataList)
       wb.save(file)

   @staticmethod
   def listToExcel(data, filepath):
       if not data:
           raise ValueError("No data to export")

       wb = Workbook()
       sheet = wb.active

       headers = list(data[0].keys())
       sheet.append(headers)

       for item in data:
           row = [str(item.get(header, "")) for header in headers]
           sheet.append(row)

       wb.save(filepath)













