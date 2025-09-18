import re

class Customer:
    def __init__(self, userid, password, name, email, account_no):
        self.userid = userid
        self.password = password
        self.name = name
        self.email = email
        self.account_no = account_no
        self.balance = 0  # Initial balance is set to 0
        self.is_logged_in = False

    def check_balance(self):
        if not self.is_logged_in:
            raise PermissionError("You must be logged in to check your balance.")
        return self.balance

    def deposit(self, amount, is_transfer=False):
        if not self.is_logged_in and not is_transfer:
            raise PermissionError("You must be logged in to deposit money.")
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        if amount > 10000:
            raise ValueError("Cannot deposit more than AUD 10,000 in a single transaction.")
        if self.balance + amount > 1000000:
            raise ValueError("Account balance cannot exceed AUD 1,000,000.")
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        if not self.is_logged_in:
            raise PermissionError("You must be logged in to withdraw money.")
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > 5000:
            raise ValueError("Cannot withdraw more than AUD 5,000 in a single transaction.")
        if self.balance - amount < 100:
            raise ValueError("Account balance cannot be less than AUD 100.")
        self.balance -= amount
        return self.balance

    def transfer(self, amount, target_customer):
        if not self.is_logged_in:
            raise PermissionError("You must be logged in to transfer money.")
        if amount <= 0:
            raise ValueError("Transfer amount must be positive.")
        if amount > 2000:
            raise ValueError("Cannot transfer more than AUD 2,000 in a single transaction.")
        if self.balance - amount < 100:
            raise ValueError("Account balance cannot be less than AUD 100 after transfer.")

        # Transfer money to target customer
        self.balance -= amount
        target_customer.deposit(amount, True)  # Use is_transfer=True to bypass login check
        print(f"Transfer of AUD {amount} to {target_customer.name} was successful.")
        return self.balance


class Bank:
    def __init__(self):
        self.customers = {}
        self.login_attempts = {}

    def validate_userid(self, userid):
        return userid.isalnum() and userid not in self.customers

    def validate_password(self, password):
        if (len(password) >= 8 and
                re.search(r'[A-Z]', password) and
                re.search(r'[0-9]', password) and
                re.search(r'[@#$%^&+=]', password)):
            return True
        return False

    def signup(self, userid, password, name, email, account_no):
        if not self.validate_userid(userid):
            raise ValueError("Userid must be unique and alphanumeric.")
        if not self.validate_password(password):
            raise ValueError(
                "Password must contain at least 8 characters, one capital letter, one number, and one special character.")

        new_customer = Customer(userid, password, name, email, account_no)
        self.customers[userid] = new_customer
        return new_customer

    def login(self, userid, password):
        if userid in self.customers:
            if userid not in self.login_attempts:
                self.login_attempts[userid] = 0
            
            if self.login_attempts[userid] >= 3:
                raise PermissionError("Account locked due to 3 unsuccessful login attempts.")

            if self.customers[userid].password == password:
                self.customers[userid].is_logged_in = True
                self.login_attempts[userid] = 0  # Reset login attempts on success
                return self.customers[userid]
            else:
                self.login_attempts[userid] += 1
                raise ValueError(f"Login failed. Attempt {self.login_attempts[userid]} of 3.")
        else:
            raise ValueError("User not found. Please sign up.")


# Interactive use case
bank = Bank()

# Two pre-existing users
bank.signup("user1001", "Password@1001", "Arjunn", "arjunn@example.com", "ACC1001")
bank.signup("user1002", "Password@1002", "Antonio", "antanio@example.com", "ACC1002")


def signup_user():
    print("Sign Up:")
    userid = input("Enter User ID (alphanumeric): ")
    password = input(
        "Enter Password (must be 8 characters, with at least one capital letter, number, and special character): ")
    name = input("Enter Name: ")
    email = input("Enter Email: ")
    account_no = input("Enter Account Number: ")

    try:
        bank.signup(userid, password, name, email, account_no)
        print("Signup successful! Initial balance: AUD 0")
    except ValueError as ve:
        print(ve)


def login_user():
    print("Login:")
    userid = input("Enter User ID: ")
    password = input("Enter Password: ")

    try:
        customer = bank.login(userid, password)
        print("Login successful!")
        return customer
    except (ValueError, PermissionError) as e:
        print(e)
    return None


# Main program loop
while True:
    print("\n1. Sign Up")
    print("2. Log In")
    print("3. Exit")

    choice = input("Choose an option: ")

    if choice == '1':
        signup_user()
    elif choice == '2':
        customer = login_user()
        if customer:
            while True:
                print("\n1. Deposit")
                print("2. Withdraw")
                print("3. Transfer")
                print("4. Check Balance")
                print("5. Log Out")
                action = input("Choose an action: ")

                try:
                    if action == '1':
                        amount = float(input("Enter amount to deposit: "))
                        customer.deposit(amount)
                        print(f"New balance: {customer.check_balance()}")
                    
                    elif action == '2':
                        amount = float(input("Enter amount to withdraw: "))
                        customer.withdraw(amount)
                        print(f"New balance: {customer.check_balance()}")
                    
                    elif action == '3':
                        target_userid = input("Enter target User ID to transfer to: ")
                        if target_userid in bank.customers:
                            amount = float(input("Enter amount to transfer: "))
                            customer.transfer(amount, bank.customers[target_userid])
                            print(f"New balance: {customer.check_balance()}")
                        else:
                            print("Target user not found.")
                    
                    elif action == '4':
                        print(f"Current balance: {customer.check_balance()}")
                    
                    elif action == '5':
                        customer.is_logged_in = False
                        print("Logged out.")
                        break
                    
                    else:
                        print("Invalid option. Please try again.")
                        
                except (ValueError, PermissionError) as e:
                    print(e)
                    
    elif choice == '3':
        print("Exiting the application.")
        break
    else:
        print("Invalid option. Please try again.")
