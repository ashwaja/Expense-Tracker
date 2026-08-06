print("Program started")

from database import get_connection

print("Imported database.py")

connection = get_connection()

print("After get_connection()")

if connection:
    print("Connected successfully!")
    connection.close()
else:
    print("Connection failed!")