from database import get_db_connection

def view_employees():
    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    query = """
        SELECT employee_id,
               employee_name,
               email,
               department,
               joining_date,
               working_hours_per_day,
               status
        FROM employees
    """

    cursor.execute(query)
    employees = cursor.fetchall()

    print("Employee Details:")

    if not employees:
        print("No employees found.")
    else:
        print("------------------------------ EMPLOYEE DETAILS ----------------------------")
        print("-" * 125)
        print(
            f"{'ID':<5}"
            f"{'NAME':<25}"
            f"{'EMAIL':<35}"
            f"{'DEPARTMENT':<20}"
            f"{'JOINING DATE':<16}"
            f"{'WORKING HOURS/DAY':<20}"
            f"{'STATUS':<12}"
        )
        print("-" * 125)

        for employee in employees:
            print(
                f"{employee[0]:<5}"
                f"{employee[1]:<25}"
                f"{employee[2]:<35}"
                f"{employee[3]:<20}"
                f"{str(employee[4] or ''):<16}"
                f"{employee[5]:<20}"
                f"{employee[6]:<12}"
            )

    cursor.close()
    connection.close()


#ADD EMPLOYEE ==========================================================
def add_employee():
    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    employee_name = input("Enter employee name: ")
    email = input("Enter employee email: ")
    department = input("Enter employee department: ")
    joining_date = input("Enter employee joining date (YYYY-MM-DD): ")
    working_hours_per_day = input("Enter employee working hours per day: ")

    query = """
        INSERT INTO employees (employee_name, email, department, joining_date, working_hours_per_day)
        VALUES (%s, %s, %s, %s, %s)
    """

    Values = (employee_name, email, department, joining_date, working_hours_per_day)


    try:
        cursor.execute(query, Values)
        connection.commit()
        print("Employee added successfully.")

    except Exception as e:
        print(f"Error adding employee: {e}")
        connection.rollback()
    
    finally:
        cursor.close()
        connection.close()


#UPDATE EMPLOYEE ======================================================
def update_employee():
    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    employee_id = input("Enter the employee ID to update: ")

    query = "SELECT * FROM employees WHERE employee_id = %s"
    cursor.execute(query, (employee_id,))
    employee = cursor.fetchone()

    if employee is None:
        print("Employee not found.")

    else:
        print("Enter New Deatils")

        employee_name = input("Enter employee name: ")
        email = input("Enter employee email: ")
        department = input("Enter employee department: ")
        joining_date = input("Enter employee joining date (YYYY-MM-DD): ")
        working_hours_per_day = input("Enter employee working hours per day: ")

        update_query = """
            UPDATE employees
            SET employee_name = %s,
                email = %s,
                department = %s,
                joining_date = %s,
                working_hours_per_day = %s
            WHERE employee_id = %s"""

        Values = (employee_name or employee[0], email or employee[1], department or employee[2], joining_date or employee[3], working_hours_per_day or employee[4], employee_id)

        try:
            cursor.execute(update_query, Values)
            connection.commit()
            print("Employee updated successfully.")

        except Exception as e:
            print(f"Error updating employee: {e}")
            connection.rollback()

        finally:
            cursor.close()
            connection.close()  



#DELETE EMPLOYEE ======================================================
def delete_employee():
    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    employee_id = input("Enter the employee ID to delete: ")

    try:
        cursor.execute("SELECT employee_name, status FROM employees WHERE employee_id = %s", (employee_id,))
        employee = cursor.fetchone()

        if employee is None:
            print("Employee not found.")
        elif employee[1] == 'INACTIVE':
            print("Employee is already inactive.")
        else:
            print("\nEmployee Name:", employee[0])
            confirm = input("Are you sure you want to deactivate? (yes/no): ")

            if confirm.lower() == 'yes':
                cursor.execute("UPDATE employees SET status = 'Inactive' WHERE employee_id = %s", (employee_id,))
                connection.commit()
                print(f"Employee '{employee[0]}' has been marked as inactive.")

            else: 
                print("Deactivation cancelled.")

    except Exception as e:
        print(f"Error deleting employee: {e}")
        connection.rollback()

    finally:
        cursor.close()
        connection.close()




def add_employee_availability():

    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n========== ADD EMPLOYEE AVAILABILITY ==========\n")

    try:

        employee_id = input("Enter Employee ID: ")

        # Check whether employee exists
        cursor.execute("""
            SELECT employee_name
            FROM employees
            WHERE employee_id = %s
            AND status = 'ACTIVE'
        """, (employee_id,))

        employee = cursor.fetchone()

        if employee is None:
            print("\nEmployee not found or inactive.")
            return

        print("\nEmployee Name:", employee[0])

        print("\nAvailability Types:")
        print("1. COMP_OFF")
        print("2. SUPPORT_DUTY")
        print("3. NIGHT_SUPPORT")
        print("4. OTHER_LEAVE")

        availability_choice = input("\nSelect Availability Type (1-4): ")

        availability_types = {
            "1": 1,
            "2": 2,
            "3": 3,
            "4": 4
        }

        if availability_choice not in availability_types:
            print("\nInvalid availability type.")
            return

        availability_type_id = availability_types[availability_choice]

        start_date = input("Enter Start Date (YYYY-MM-DD): ")
        end_date = input("Enter End Date (YYYY-MM-DD): ")

        unavailable_hours = input("Enter Unavailable Hours Per Day: ")

        remarks = input("Enter Remarks: ")

        cursor.execute("""
            INSERT INTO employee_availability
            (
                employee_id,
                availability_type_id,
                start_date,
                end_date,
                unavailable_hours_per_day,
                remarks
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            employee_id,
            availability_type_id,
            start_date,
            end_date,
            unavailable_hours,
            remarks
        ))

        connection.commit()

        print("\nEmployee availability added successfully!")

    except Exception as e:

        connection.rollback()

        print("\nError:", e)

    finally:

        cursor.close()
        connection.close()




def view_employee_availability():

    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n========== EMPLOYEE AVAILABILITY RECORDS ==========\n")

    try:

        cursor.execute("""
            SELECT
                ea.availability_id,
                e.employee_name,
                at.type_name,
                ea.start_date,
                ea.end_date,
                ea.unavailable_hours_per_day,
                ea.remarks

            FROM employee_availability ea

            INNER JOIN employees e
                ON ea.employee_id = e.employee_id

            INNER JOIN availability_types at
                ON ea.availability_type_id = at.availability_type_id

            ORDER BY ea.start_date
        """)

        records = cursor.fetchall()

        if not records:
            print("No employee availability records found.")

        else:

            print(
                f"{'ID':<6}"
                f"{'Employee':<20}"
                f"{'Type':<18}"
                f"{'Start Date':<15}"
                f"{'End Date':<15}"
                f"{'Hours':<10}"
                f"{'Remarks':<20}"
            )

            print("-" * 104)

            for record in records:

                print(
                    f"{record[0]:<6}"
                    f"{record[1]:<20}"
                    f"{record[2]:<18}"
                    f"{str(record[3]):<15}"
                    f"{str(record[4]):<15}"
                    f"{str(record[5]):<10}"
                    f"{str(record[6] or ''):<20}"
                )

            print("-" * 104)

    except Exception as e:

        print("\nError:", e)

    finally:

        cursor.close()
        connection.close()



def update_employee_availability():

    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n========== UPDATE EMPLOYEE AVAILABILITY ==========\n")

    try:

        availability_id = input("Enter Availability ID: ")

        cursor.execute("""
            SELECT
                availability_id,
                employee_id,
                availability_type_id,
                start_date,
                end_date,
                unavailable_hours_per_day,
                remarks
            FROM employee_availability
            WHERE availability_id = %s
        """, (availability_id,))

        record = cursor.fetchone()

        if record is None:
            print("\nAvailability record not found.")
            return

        print("\nExisting Record:")
        print("Employee ID:", record[1])
        print("Start Date:", record[3])
        print("End Date:", record[4])
        print("Unavailable Hours:", record[5])
        print("Remarks:", record[6])

        print("\nAvailability Types:")
        print("1. COMP_OFF")
        print("2. SUPPORT_DUTY")
        print("3. NIGHT_SUPPORT")
        print("4. OTHER_LEAVE")

        choice = input("\nSelect New Availability Type (1-4): ")

        availability_types = {
            "1": 1,
            "2": 2,
            "3": 3,
            "4": 4
        }

        if choice not in availability_types:
            print("\nInvalid availability type.")
            return

        availability_type_id = availability_types[choice]

        start_date = input("Enter New Start Date (YYYY-MM-DD): ")
        end_date = input("Enter New End Date (YYYY-MM-DD): ")

        unavailable_hours = input("Enter New Unavailable Hours Per Day: ")

        remarks = input("Enter New Remarks: ")

        cursor.execute("""
            UPDATE employee_availability
            SET
                availability_type_id = %s,
                start_date = %s,
                end_date = %s,
                unavailable_hours_per_day = %s,
                remarks = %s
            WHERE availability_id = %s
        """, (
            availability_type_id,
            start_date,
            end_date,
            unavailable_hours,
            remarks,
            availability_id
        ))

        connection.commit()

        print("\nEmployee availability updated successfully!")

    except Exception as e:

        connection.rollback()

        print("\nError:", e)

    finally:

        cursor.close()
        connection.close()
