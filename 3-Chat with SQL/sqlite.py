import sqlite3

# Connection to the sqlite database
connection = sqlite3.connect("student.db")

# Create a cursor object to insert record and create table in this database
cursor = connection.cursor()

# Creating a table
table_info = '''
    create table STUDENT(
        NAME VARCHAR(25), 
        CLASS VARCHAR(25),
        SECTION VARCHAR(25),
        MARKS INT
    )
'''
cursor.execute(table_info)

# Inserting records in the table
cursor.execute('''insert into STUDENT values('Swastika', 'Data Science', 'A', '90')''')
cursor.execute('''insert into STUDENT values('Nitesh', 'Data Science', 'A', '80')''')
cursor.execute('''insert into STUDENT values('John', 'Devops', 'B', '78')''')
cursor.execute('''insert into STUDENT values('Mukesh', 'Devops', 'A', '92')''')
cursor.execute('''insert into STUDENT values('Kritika', 'Data Science', 'B', '87')''')

# Displaying all records
print('The inserted records are:')
data_records = cursor.execute('select * from STUDENT')

for record in data_records: # Every record is in the form of a list
    print(record)

# Commit the changes in the database
connection.commit()
connection.close()