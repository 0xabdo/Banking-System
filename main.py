import sqlite3
from datetime import datetime


# open a connection with the database
connection = sqlite3.connect("bank.db")
cursor = connection.cursor()


# creating the database table
cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    account_number INTEGER PRIMARY KEY,
    holder_name TEXT,
    account_type TEXT,
    balance 
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS bank_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_number INTEGER,
    action TEXT,
    amount REAL,
    date TEXT,
    related_account
)
""")
#closing connection
connection.commit()
connection.close()

# defining the variables
class Account:
    def __init__(self, account_number, holder_name, account_type, balance):
        self.account_number = account_number
        self.holder_name = holder_name
        self.account_type = account_type
        self.balance = balance

    def show_details(self):
        print("\nAccount Number:", self.account_number)
        print("Holder Name:", self.holder_name)
        print("Account Type:", self.account_type)
        print("Balance:", self.balance)


class Transaction:
    def __init__(self, transaction_id, account_number, action, amount, time):
        self.transaction_id = transaction_id
        self.account_number = account_number
        self.action = action
        self.amount = amount
        self.time = time

# the bank system
class banksystem:
    
    # account creation function
    def create_account(self, number, name, account_type, amount):
        
        #checking if the amount is bigger than 0
        if amount <= 0:
            print("Initial deposit must be greater than zero")
            return
        
        # open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()
        
        # inserting the variables into the table
        try:
            cursor.execute(
                "INSERT INTO accounts VALUES (?, ?, ?, ?)",
                (number, name, account_type, amount),
            )

            connection.commit()
            print("Account created successfully!")

        except sqlite3.IntegrityError:
            print("Account number already exists.")

        finally:
            connection.close()
            
    # view account fuction
    def view_account(self, number):
        
        # open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()
        
        # fetch the table to get the account by account number
        cursor.execute("SELECT * FROM accounts WHERE account_number = ?", (number,))
        
        #getting the first row
        data = cursor.fetchone()
        connection.close()

        if data:
            # create an Account object
            account = Account(data[0], data[1], data[2], data[3])
            # calling show details function
            account.show_details()
        else:
            print("Account not found.")
            
    # deposit function
    def deposit(self, number, amount):

        if amount <= 0:
            print("Initial deposit must be greater than zero")
            return
        
        # open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()
        
        #updateing the user balance by id
        cursor.execute(
            "UPDATE accounts SET balance = balance + ? WHERE account_number = ?",
            (amount, number),
        )
        #checking if user is there or no
        if cursor.rowcount == 0:
            print("account not found")
            
        # adding the transaction in the transaction history table
        else:
            cursor.execute(
                """INSERT INTO bank_transactions (account_number, action, amount, date, related_account) 
          VALUES (?, ?, ?, ?, ?)""",
                (number, "Deposite", amount, str(datetime.now()), None),
            )

            connection.commit()
            print("Deposit successful")
            connection.close()
            
    # withdraw function
    def withdraw(self, number, amount):
        
        # open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()
        
        # Fetch balance by id
        cursor.execute(
            "SELECT balance FROM accounts WHERE account_number = ?", (number,)
        )
        data = cursor.fetchone()

        # check if account is there or no
        if data is None:
            print("Account not found.")
            
        # checking if account less than 0
        elif amount <= 0:
            print("Amount must be greater than zero.")
            
        # checking if the user have enough funds to withdraw
        elif amount > data[0]:
            print("Insufficient balance. Your balance is:", data[0])

        else:
            # taking away the balance after withdraw
            cursor.execute(
                "UPDATE accounts SET balance = balance - ? WHERE account_number = ?",
                (amount, number),
            )
            
        # adding the transaction in the transaction history
        cursor.execute(
            """
            INSERT INTO bank_transactions
            (account_number, action, amount, date, related_account)
            VALUES (?, ?, ?, ?, ?)
        """,
            (number, "Withdrawal", amount, str(datetime.now()), None),
        )

        connection.commit()
        print("Withdrawal successful!")
        connection.close()

    # Transfer Function
    def transfer(self, sender, receiver, amount):

        # Checking if amount is more than 0
        if amount <= 0:
            print("Amount must be greater than zero.")
            return
        
        # Checking whether the sender is sending money to themselves
        if sender == receiver:
            print("Cannot transfer to the same account.")
            return
        
        # Open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()

        try:
            # fetching the sender balance by id
            cursor.execute(
                "SELECT balance FROM accounts WHERE account_number = ?", (sender,)
            )
            sender_data = cursor.fetchone()
            
            # fetching the receiver balance by id
            cursor.execute(
                "SELECT * FROM accounts WHERE account_number = ?", (receiver,)
            )
            receiver_data = cursor.fetchone()

            # checking the sender account
            if sender_data is None:
                print("Sender account not found.")
                
            # checking the receiver account
            elif receiver_data is None:
                print("Receiver account not found.")
                
            # checking if the sender have the funds
            elif sender_data[0] < amount:
                print("Insufficient balance.")

            else:
                # taking away the amount from the sender
                cursor.execute(
                    "UPDATE accounts SET balance = balance - ? WHERE account_number = ?",
                    (amount, sender),
                )
                
                # adding the amount to the receiver
                cursor.execute(
                    "UPDATE accounts SET balance = balance + ? WHERE account_number = ?",
                    (amount, receiver),
                )
                # defining the date variable
                date = str(datetime.now())
                
                # adding the transfer to the transaction history for the receiver
                cursor.execute(
                    """
                        INSERT INTO transactions
                        (account_number, action, amount, date, related_account)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                    (sender, "Transfer", amount, date, receiver),
                )
                
                # adding the transfer to the transaction history for the sender
                cursor.execute(
                    """
                        INSERT INTO transactions
                        (account_number, action, amount, date, related_account)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                    (receiver, "Transfer", amount, date, sender),
                )

                connection.commit()
                print("Transfer successful!")
                
        # debugging handling
        except Exception as error:
            connection.rollback()
            print("Transfer failed:", error)
            connection.close()
            
    # transaction history function
    def transaction_history(self, number):

        # open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()
        
        # fetching ALL the transactions by account number
        cursor.execute(
            "SELECT * FROM bank_transactions Where account_number = ?", (number,)
        )
        transactions = cursor.fetchall()
        connection.commit()
        connection.close()

        # checking if there is no transactions
        if not transactions:
            print("No transactions found.")
            return
        
        # transaction details print handling
        print("\nTransaction History")
        for transaction in transactions:
            print("-------------------------")
            print("Transaction ID:", transaction[0])
            print("Action:", transaction[2])
            print("Amount:", transaction[3])
            print("Date:", transaction[4])
            print("Related Account:", transaction[5])

    # show all accounts function
    def show_all(self):
        
        # open a connection with the database
        connection = sqlite3.connect("bank.db")
        cursor = connection.cursor()
        
        #fetching all the accounts from the table
        cursor.execute("SELECT * FROM accounts")
        accounts = cursor.fetchall()
        connection.close()

        #checking if the table is empty
        if not accounts:
            print("No Accounts")
            return
        
        # create an Account object
        accounts = Account(accounts[0], accounts[1], accounts[2], accounts[3])
        
        # calling the show details function
        accounts.show_details()

# creating object for the fuction to call in main
bank = banksystem()

# menu loop
while True:
    
   # asking the user for the service number and after he choose it move him to the inputs menu to fill the info :
    print("\n===== BANKING SYSTEM =====")
    print("1. Create Account")
    print("2. View Account")
    print("3. Deposit Money")
    print("4. Withdraw Money")
    print("5. Transfer Money")
    print("6. Transaction History")
    print("7. Show All Accounts")
    print("0. Exit")

    choice = input("Enter your choice: ")

    try:
        
        if choice == "1":
            number = input("Enter account number: ")
            name = input("Enter holder name: ")
            account_type = input("Enter account type (Savings/Checking): ")
            amount = float(input("Enter initial deposit: "))
            
            # calling the bank function and sending the inputs to it
            bank.create_account(number, name, account_type, amount)

        elif choice == "2":
            number = input("Enter account number: ")
            bank.view_account(number)

        elif choice == "3":
            number = input("Enter account number: ")
            amount = float(input("Enter initial deposit: "))
            bank.deposit(number, amount)

        elif choice == "4":
            number = input("Enter account number: ")
            amount = float(input("Enter initial withdraw: "))
            bank.withdraw(number, amount)

        elif choice == "5":
            number = input("Enter account number: ")
            number2 = input(
                "Enter account number for the person u want to transfer to: "
            )
            amount = float(input("Enter initial transfer Amount: "))
            bank.transfer(number, number2, amount)

        elif choice == "6":
            number = input("Enter account number: ")
            bank.transaction_history(number)

        elif choice == "7":
            bank.show_all()

        elif choice == "0":
            print("Goodbye!")
            # break the loop and stops the code
            break
        
        # Checking if the user add number that is not on the list
        else:
            print("Invalid choice.")
    # Checking if the user add number that is not on the list and asking him to add a vaild number to continue
    except ValueError:
        print("Please enter a valid number.")
