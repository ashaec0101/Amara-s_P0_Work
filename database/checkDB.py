import sqlite3
#see users
connection = sqlite3.connect("revature_expense_manager.db")
cursor = connection.cursor()

cursor.execute("SELECT * FROM users")
print(cursor.fetchall())


#see expenses
cursor.execute("SELECT * FROM expenses")
print(cursor.fetchall())

connection.close()