import mysql.connector
import os
from dotenv import load_dotenv
load_dotenv()
password = os.getenv("DB_PASSWORD")
mydb = mysql.connector.connect(
    host = "localhost",
    user = "root",
    password = password, 
    port = 3307,
    # database = "pd"
)

my_cursor = mydb.cursor()

# my_cursor.execute("CREATE DATABASE pd")
# my_cursor.execute("SHOW DATABASES")


# for db in my_cursor:
#      print(db)
     
