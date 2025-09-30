import hashlib
import csv

def register():
    """Handles new user registration."""
    username = input("Enter a new username: ")
    password = input("Create a password: ")
    
    # Hash the password for secure storage
    hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    # Check if the username already exists
    with open('users.csv', 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            if row[0] == username:
                print("Username already exists. Please choose a different one.")
                return
    
    # Save the new user to the CSV file
    with open('users.csv', 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([username, hashed_password])
    
    print("Registration successful!")

# Example usage:
# register()
def login():
    """Handles user login."""
    username = input("Enter your username: ")
    password = input("Enter your password: ")
    
    # Hash the password to compare with the stored hash
    hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    # Check if the username and password match a record in the CSV file
    with open('users.csv', 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            if row[0] == username and row[1] == hashed_password:
                print(f"Welcome back, {username}!")
                return True
    
    print("Invalid username or password.")
    return False

# Example usage:
# if login():
#    print("Access granted.")
# else:
#    print("Access denied.")