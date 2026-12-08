import mysql.connector

def get_db_connection():
    try:

        connection = mysql.connector.connect(
        host='localhost',
            user='root',
            password='Mysql@2855',
            database='developer_management_system'
        )    
        return connection

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None