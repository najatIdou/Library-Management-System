import json
from jsonutil import BaseJson
from openpyxl import Workbook,load_workbook
class UserDao:
    def login(self,username,password):
        f = open('config.json',mode='r')
        data = json.load(f)
        for user in data:
            uname = user['username']
            pwd = user['password']
            if uname==username and pwd == password:
                return True
        return False
class BookDao(BaseJson):
    def list(self):
        return super().readJson('books.json')
class ExcelDao:
    def export(self, filepath):
        books = BaseJson.readJson('books.json')
        if not books:  # Check if there are any books
            print("No books data to export")
            return False

        wb = Workbook()
        sheet = wb.active

        # Get all headers from the first book
        headers = list(books[0].keys()) if books else []

        # Write headers to Excel file
        sheet.append(headers)

        # Write each book's info
        for book in books:
            # Create a row in the correct order of headers
            row = [book.get(header, "") for header in headers]
            sheet.append(row)

        try:
            wb.save(filepath)
            print(f'Export successful! Saved in: {filepath}')
            return True
        except Exception as e:
            print(f'Error saving Excel file: {str(e)}')
            return False
        finally:
            wb.close()
