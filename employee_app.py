import sqlite3
import hashlib
from getpass import getpass

#Connect to the database
connection = sqlite3.connect("revature_expense_manager.db")
cursor = connection.cursor()

print(">>> EMPLOYEE EXPENSE MANAGER <<<") #Title
#TEST USER LOG IN : username: testUser1 or testUser2, password: 1234
#Login or sign up menu
print("\n1. Login")
print("2. Sign Up")

choice = input("Choose 1 or 2 to continue: ")
#Sign up possibly temporary
if choice == "2":
    print("\n >>> SIGN UP <<<")

    username = input("Create username: ")
    password = getpass("Create password (Password will not display upon entry.): ")
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    

    #insert new user always as employee as of now
    try:
        cursor.execute("""
        INSERT INTO users (username, password, role)
        VALUES(?, ?, ?)
        """, (username, hashed_password, "employee"))

        connection.commit()
        print("Account created! Please restart and log in.")

    except sqlite3.IntegrityError:
        print("Username already exists.")
    connection.close()
    exit()

#Create login

username = input("Username: ")
password = getpass("Password (Will not display upon entry.): ")
hashed_password = hashlib.sha256(password.encode()).hexdigest()
#Select users from database by username and password to validate login
cursor.execute("""
SELECT user_id, username, role
FROM users
WHERE username = ? AND password = ?
""", (username,hashed_password))

user = cursor.fetchone()

#Validate the login
if not user:
    print("Invalid login")
    connection.close()
    exit()

user_id=user[0]
role = user[2]

if role != "employee":
    print("Access denied. This app is for employees only.")
    connection.close()
    exit()

print(f"\nWelcome {role} {user[1]}!")

#Create employee menu
while True:
    print("\n>>> MENU <<<")
    print("1. Submit Expense")
    print("2. View My Expenses")
    print("3. Edit Pending Expense")
    print("4. Delete Pending Expense")
    print("5. View History (Approved/Denied Requests)")
    print("6. Logout")

    choice = input("Type a number from the menu and hit enter: ")
    #Submit Expense
    if choice == "1":
        try: 
            amount = float(input("Enter your expense amount: "))
            description = input("Reason for expense request: ")
            date = input("Enter date of expense (YYYY-MM-DD): ")

            #Put this info into the database:
            cursor.execute("""
            INSERT INTO expenses(user_id, amount, description, date, status)
            VALUES (?,?,?,?,?)
            """, (user_id, amount, description, date, "pending"))
            
            connection.commit()
            print("Expense submitted successfully! It is now pending approval.")

        except ValueError:
            print("Invalid entry. Please try again.")
        
        #View expenses in db
    elif choice == "2":
        cursor.execute("""
        SELECT expense_id, amount, description, date, status
        FROM expenses
        WHERE user_id = ?
        """,(user_id,))

        expenses = cursor.fetchall()

        if len(expenses) == 0:
            print("No expenses found.")
        else:
            print("\nYour expenses: ")
            for exp in expenses:
                print(f"ID: {exp[0]} -- Amount: ${exp[1]:.2f} -- Description: {exp[2]} -- Date: {exp[3]} -- STATUS: {exp[4]}")
    #EDIT EXPENSE
    elif choice == "3":
        expense_id = input("Enter expense ID to edit: ")

        try:
            new_amount = float(input("New amount: "))
            new_description = input("New description: ")

            cursor.execute("""
            UPDATE expenses
            SET amount = ?, description = ?
            WHERE expense_id = ? AND user_id = ? AND status = 'pending'
            """, (new_amount, new_description, expense_id, user_id))

            connection.commit()
            if cursor.rowcount == 0:
                print("No pending expense found with that ID.")
            else:
                print(f"Expense {expense_id} has been updated successfully. Your new amount is {new_amount:.2f}. The description is now: {new_description}")
            
        except ValueError:
            print("Invalid entry.")
    #Delete expense
    elif choice == "4":
        expense_id = input("Enter the expense you would like to delete by its ID: ")

        cursor.execute("""
        DELETE FROM expenses
        WHERE expense_id = ? AND user_id = ? AND status = 'pending'
        """,(expense_id,user_id))

        connection.commit()
        if cursor.rowcount == 0:
            print("No pending expense found with that ID.")
        else:
            print(f"Expense {expense_id} has been deleted.")
        #HISTORY (Approved or Denied)
    elif choice == "5":
        cursor.execute("""
        SELECT expense_id, amount, description, date, status
        FROM expenses
        WHERE user_id = ?
        AND status IN ('approved', 'denied')
        """,(user_id,))

        expenses = cursor.fetchall()

        if not expenses:
            print("No history was found.")
        else:
            for exp in expenses:
                print(f"ID: {exp[0]} -- Amount: ${exp[1]:.2f} -- Description: {exp[2]} -- Date: {exp[3]} -- STATUS: {exp[4]}")
                # Total Approved and Total Denied
                #Total Approved
                cursor.execute("""
                SELECT SUM(amount)
                FROM expenses
                WHERE user_id = ?
                AND status = 'approved'
                """, (user_id,))

                approved_total = cursor.fetchone()[0]

                if approved_total is None:
                    approved_total = 0

                # Total Denied
                cursor.execute("""
                SELECT SUM(amount)
                FROM expenses
                WHERE user_id = ?
                AND status = 'denied'
                """, (user_id,))

                denied_total = cursor.fetchone()[0]

                if denied_total is None:
                    denied_total = 0

                print(f"\nTotal Approved Expenses: ${approved_total:.2f}")
                print(f"Total Denied Expenses: ${denied_total:.2f}")
        #LOGOUT
    elif choice == "6":
        print(f"Goodbye, {username}. You have logged out.")
        connection.close()
        break

    else:
        print("You can only select a numerical value from the menu. Your entry was invalid.")