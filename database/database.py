import sqlite3

#define connection and cursor
#connection is used to connect to a database
#cursor is used to interact with the database like creating and modifying tables
connection = sqlite3.connect('revature_expense_manager.db') #Here I set the name of the database
#create a cursor type
cursor = connection.cursor()

#create users table

command1 = """
CREATE TABLE IF NOT EXISTS users(
user_id INTEGER PRIMARY KEY,
username TEXT UNIQUE NOT NULL,
password TEXT NOT NULL,
role TEXT NOT NULL 
)
"""

cursor.execute(command1)

#create expenses table
command2="""
CREATE TABLE IF NOT EXISTS expenses(
expense_id INTEGER PRIMARY KEY, 
user_id INTEGER NOT NULL,
amount REAL NOT NULL,
description TEXT NOT NULL,
date TEXT NOT NULL,
status TEXT NOT NULL,
FOREIGN KEY(user_id) REFERENCES users(user_id)
)
"""

cursor.execute(command2)

#create approvals table
command3="""
CREATE TABLE IF NOT EXISTS approvals(
approval_id INTEGER PRIMARY KEY,
expense_id INTEGER,
status TEXT,
reviewer INTEGER,
comment TEXT,
review_date TEXT,
FOREIGN KEY(expense_id) REFERENCES expenses(expense_id)
)
"""

cursor.execute(command3)
#Save the tables
connection.commit()
#close the database
connection.close()
