from database import get_db_connection
from datetime import datetime, timedelta



def add_project():
    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("-------Add New Project-------")

    project_name = input("Enter project name: ")
    description = input("Enter project description: ")
    start_date = input("Enter project start date (YYYY-MM-DD): ")

    try:
        cursor.execute("SELECT stage_id FROM project_stages WHERE stage_name = 'DEV'")
        stage = cursor.fetchone()

        if stage is None:
            print("DEV stage not found in the database")

        dev_stage_id = stage[0]

        # Insert the new project into the projects table
        cursor.execute("""
                INSERT INTO projects
                (project_name, description, start_date,
                current_stage_id, status, created_by)
                VALUES (%s, %s, %s, %s, 'ACTIVE', NULL)
            """, (
                project_name,
                description,
                start_date,
                dev_stage_id
            ))

        project_id = cursor.lastrowid


        # Create the first stage history record
        cursor.execute("""
            INSERT INTO project_stage_history
            (project_id, stage_id, sequence_number,
                start_date, end_date, status)
            VALUES (%s, %s, 1, %s,
                    DATE_ADD(%s, INTERVAL 13 DAY), 'ACTIVE')
        """, (
            project_id,
            dev_stage_id,
            start_date,
            start_date
        ))

        connection.commit()

        print("\nProject Created Successfully!")
        print("Project ID:", project_id)
        print("Current Stage: DEV")

    except Exception as e:
        connection.rollback()
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()


#-------------------VIEW PROJECTS ---------------------------------------------------------
def view_projects():

    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    query = """
        SELECT
            p.project_id,
            p.project_name,
            p.description,
            p.start_date,
            ps.stage_name,
            p.status
        FROM projects p
        LEFT JOIN project_stages ps
            ON p.current_stage_id = ps.stage_id
        ORDER BY p.project_id
    """

    try:
        cursor.execute(query)
        projects = cursor.fetchall()

        print("\n========================== ALL PROJECTS ==========================\n")

        if not projects:
            print("No projects found.")

        else:
            print("-" * 125)

            print(
                f"{'ID':<5}"
                f"{'PROJECT NAME':<25}"
                f"{'DESCRIPTION':<35}"
                f"{'START DATE':<16}"
                f"{'STAGE':<18}"
                f"{'STATUS':<12}"
            )

            print("-" * 125)

            for project in projects:

                print(
                    f"{project[0]:<5}"
                    f"{project[1]:<25}"
                    f"{str(project[2] or '')[:33]:<35}"
                    f"{str(project[3]):<16}"
                    f"{str(project[4] or ''):<18}"
                    f"{project[5]:<12}"
                )

            print("-" * 125)

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        connection.close()




#-----------------------------UPDATE PROJECT DETAILS---------------------------------------------------------
def update_project():
    connection = get_db_connection()

    if connection is None:
        return

    print("\n========== UPDATE PROJECT ==========\n")
    cursor = connection.cursor()
    project_id = input("Enter the project ID to update: ")

    try:
        cursor.execute("SELECT project_name, description FROM projects WHERE project_id = %s", (project_id,))
        project = cursor.fetchone()

        if project is None:
            print("Project not found.")
            return
        else:
            print("\nCurrent Project Details:\n")
            print(f"Current Project Name: {project[0]}")
            print(f"Current Description: {project[1]}")

            print("\nEnter Updated Details:\n")
            
            new_project_name = input("Enter new project name (leave blank to keep current): ")
            new_description = input("Enter new description (leave blank to keep current): ")

            cursor.execute("""
                UPDATE projects
                SET project_name = %s, description = %s 
                WHERE project_id = %s
            """, (new_project_name or project[0], new_description or project[1], project_id))

            connection.commit()
            print("\nProject details updated successfully.")

    except Exception as e:
        connection.rollback()
        print("Error:", e)

    finally:
        cursor.close()
        connection.close()



#-----------------------------UPDATE PROJECT STATUS---------------------------------------------------------
def update_project_status():

    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n========== UPDATE PROJECT STATUS ==========\n")

    project_id = input("Enter Project ID: ")

    try:
        # Check whether project exists
        cursor.execute("""
            SELECT project_name, status
            FROM projects
            WHERE project_id = %s
        """, (project_id,))

        project = cursor.fetchone()

        if project is None:
            print("\nProject not found.")

        else:
            print("\nProject Name:", project[0])
            print("Current Status:", project[1])

            print("\nAvailable Status:")
            print("1. ACTIVE")
            print("2. PAUSED")
            print("3. COMPLETED")
            print("4. CANCELLED")

            choice = input("\nSelect New Status: ")

            status_options = {
                "1": "ACTIVE",
                "2": "PAUSED",
                "3": "COMPLETED",
                "4": "CANCELLED"
            }

            new_status = status_options.get(choice)

            if new_status is None:
                print("\nInvalid Choice.")

            else:
                cursor.execute("""
                    UPDATE projects
                    SET status = %s
                    WHERE project_id = %s
                """, (new_status, project_id))

                connection.commit()

                print("\nProject Status Updated Successfully!")
                print("New Status:", new_status)

    except Exception as e:
        connection.rollback()
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()



def view_project_stage_history():

    connection = get_db_connection()
    if connection is None:
        return
    cursor = connection.cursor()
    print("\n========== VIEW PROJECT STAGE HISTORY ==========\n")
    project_id = input("Enter Project ID: ")

    try:
        cursor.execute("""SELECT
                p.project_name,
                h.stage_history_id,
                ps.stage_name,
                h.sequence_number,
                h.start_date,
                h.end_date,
                h.status
            FROM project_stage_history h
            INNER JOIN projects p
                ON h.project_id = p.project_id
            INNER JOIN project_stages ps
                ON h.stage_id = ps.stage_id
            WHERE h.project_id = %s
            ORDER BY h.sequence_number
        """, (project_id,))

        stages = cursor.fetchall()

        if stages is None:
            print("\nProject not found.")

        else:
            print("\nProject Name:", stages[0][0])

            print("-" * 105)

            print(
                f"{'Stage':<18}"
                f"{'Start Date':<18}"
                f"{'End Date':<18}"
                f"{'Status':<18}"
                f"{'Buffer Days':<15}"
            )

            print("-" * 105)

            for stage in stages:

                stage_history_id = stage[1]

                cursor.execute("""
                    SELECT buffer_date, buffer_type
                    FROM project_stage_buffer_days
                    WHERE stage_history_id = %s
                    order by buffer_date
                """, (stage_history_id,))

                buffer_days = cursor.fetchall()

                buffer_text = ", ".join([f"{day[0]} {day[1]}" for day in buffer_days])

                if not buffer_text:
                    buffer_text = "Not selected"

                print(
                    f"{stage[2]:<18}"
                    f"{str(stage[4]):<18}"
                    f"{str(stage[5]):<18}"
                    f"{stage[6]:<18}"
                    f"{buffer_text:<15}"
                )

                print("-" * 105)

    except Exception as e:
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()


#-----------------------------ADD BUFFER DAYS----------------------------------------
def add_stage_buffer_days():
    connection = get_db_connection()
    if connection is None:
        return
    cursor = connection.cursor()

    print("\n========== ADD BUFFER DAYS TO PROJECT STAGE ==========\n")
    project_id = int(input("Enter the project ID:"))

    try:
        cursor.execute("""
            SELECT stage_history_id, start_date, end_date
            FROM project_stage_history
            WHERE project_id = %s
            AND status = 'ACTIVE'
        """, (project_id,))

        stage = cursor.fetchone()
        if stage is None:
            print('\nNO active stage is found for this project')

        stage_history_id = stage[0]
        start_date = stage[1]
        end_date = stage[2]

        #Check buffer days if they already exist or not
        cursor.execute("""SELECT count(*) FROM project_stage_buffer_days 
                          WHERE stage_history_id = %s""",(stage_history_id,))

        count = cursor.fetchone()[0]

        if count > 0:
            print('\nBuffer days are already selected')
            return

        print(F'\nSTART DATE: {start_date}')
        print(F'\nEND DATE: {end_date}')

        #Get details for buffer date from admin


        # (OPTION) - TO ASSIGN PLANNING DATE AND COMPLETION DATE AS SAME AS START_DATE AND END_DATE RESPECTIVELY

        # Take Planning date
        planning_text = input(
            "Enter Planning Buffer Date (YYYY-MM-DD): "
        )

        planning_date = datetime.strptime(
            planning_text, "%Y-%m-%d"
        ).date()
        
        completion_text = input(
            "\nEnter Completion Buffer Date (YYYY-MM-DD): "
        )

        completion_date = datetime.strptime(
            completion_text, "%Y-%m-%d"
        ).date()

        


        #ALL conditions to check

        if completion_date <= planning_date:
            print("\nInvalid! Your completion date is before your planning date or both days has assign in same date")
            return


        # Check whether dates are inside the stage
        if not (start_date <= completion_date <= end_date):
            print("\nCompletion date must be within the stage dates.")
            return

        if not (start_date <= planning_date <= end_date):
            print("\nPlanning date must be within the stage dates.")
            return

        # Check whether dates are weekdays
        if completion_date.weekday() >= 5:
            print("\nCompletion date cannot be Saturday or Sunday.")
            return

        if planning_date.weekday() >= 5:
            print("\nPlanning date cannot be Saturday or Sunday.")
            return

        # Save Completion buffer day
        cursor.execute("""
            INSERT INTO project_stage_buffer_days
            (stage_history_id, buffer_date, buffer_type)
            VALUES (%s, %s, 'COMPLETION')
        """, (stage_history_id, completion_date))

        # Save Planning buffer day
        cursor.execute("""
            INSERT INTO project_stage_buffer_days
            (stage_history_id, buffer_date, buffer_type)
            VALUES (%s, %s, 'PLANNING')
        """, (stage_history_id, planning_date))

        connection.commit()

        print("\nTwo buffer days selected successfully!")

        print("Completion:", completion_date)
        print("Planning:", planning_date)

    except ValueError:
        connection.rollback()
        print("\nInvalid date format. Please use YYYY-MM-DD.")

    except Exception as e:
        connection.rollback()
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()


def move_project_to_next_stage():
    connection = get_db_connection()
    if connection is None:
        return

    cursor = connection.cursor()

    print("-------------------Confirmation to move to next stage------------------")

    project_id = int(input('Enter the project ID: '))

    try:
         # Check project status and find its active stage
        cursor.execute("""
            SELECT
                p.status,
                h.stage_history_id,
                h.stage_id,
                h.sequence_number,
                h.end_date,
                ps.stage_name,
                ps.stage_order
            FROM projects p
            INNER JOIN project_stage_history h
                ON p.project_id = h.project_id
            INNER JOIN project_stages ps
                ON h.stage_id = ps.stage_id
            WHERE p.project_id = %s
            AND h.status = 'ACTIVE'
        """, (project_id,))

        current_stage = cursor.fetchone()

        if current_stage is None:
            print("\nNo active stage is found")

        project_status = current_stage[0]
        stage_history_id = current_stage[1]
        sequence_number = current_stage[3]
        current_end_date = current_stage[4]
        current_stage_name = current_stage[5]
        current_stage_order = current_stage[6]

        if project_status != 'ACTIVE':
            print('\n This project is not active')
            return

        cursor.execute("""SELECT count(*) FROM project_stage_buffer_days 
                          WHERE stage_history_id = %s""",(stage_history_id,))

        count = cursor.fetchone()[0]
        
        if count !=2:
            print('\nBuffer days are not selected yet, please select the buffer days first')
            return

        #find next stage
        cursor.execute("""SELECT stage_id, stage_name
                        FROM project_stages
                        WHERE stage_order > %s
                        ORDER BY stage_order
                        LIMIT 1
                            """,(current_stage_order,))

        next_stage = cursor.fetchone()

        if next_stage is None:
            print("\nThis project is already at the final stage.")
            return

        next_stage_id = next_stage[0]
        next_stage_name = next_stage[1]

        next_start_date = current_end_date + timedelta(days=1)
        next_end_date = next_start_date + timedelta(days = 13)

        confirmation = input( "\nDo you want to move this project? (yes/no): ")

        if confirmation.lower() != "yes":
            print("\nStage movement cancelled.")
            return

        cursor.execute("""UPDATE project_stage_history
                          SET status = 'COMPLETED'
                          WHERE stage_history_id = %s
                        """,(stage_history_id,))

        #create next stage history
        cursor.execute(""" INSERT INTO project_stage_history
            (
                project_id,
                stage_id,
                sequence_number,
                start_date,
                end_date,
                status
            )
            VALUES (%s, %s, %s, %s, %s, 'ACTIVE')
        """, (
            project_id,
            next_stage_id,
            sequence_number + 1,
            next_start_date,
            next_end_date
        ))

        # Update the current stage in projects table
        cursor.execute("""
            UPDATE projects
            SET current_stage_id = %s
            WHERE project_id = %s
        """, (next_stage_id, project_id))

        connection.commit()

        print("\nProject moved successfully!")
        print("Previous Stage:", current_stage_name)
        print("Current Stage:", next_stage_name)

    except Exception as e:
        connection.rollback()
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()



#-------------------------------VIEW EMPLOYEE WORKLOAD---------------------------------------
def view_employee_workload():

    connection = get_db_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    print("\n========== EMPLOYEE WORKLOAD ==========\n")

    try:

        cursor.execute("""
            SELECT
                e.employee_id,
                e.employee_name,
                e.working_hours_per_day,

                COALESCE(
                    SUM(
                        CASE
                            WHEN pm.membership_status
                            IN ('PROPOSED', 'APPROVED', 'ACTIVE')
                            THEN pm.allocated_hours_per_day
                            ELSE 0
                        END
                    ), 0
                ) AS allocated_hours

            FROM employees e

            LEFT JOIN project_members pm
                ON e.employee_id = pm.employee_id

            WHERE e.status = 'ACTIVE'

            GROUP BY
                e.employee_id,
                e.employee_name,
                e.working_hours_per_day

            ORDER BY allocated_hours ASC
        """)


        employees = cursor.fetchall()

        if not employees:
            print('\nNo active employee found')

            return

        else:

            print(
                f"{'ID':<8}"
                f"{'Employee Name':<22}"
                f"{'Working Hours':<18}"
                f"{'Allocated Hours':<18}"
                f"{'Available Hours':<18}"
            )

            print("-" * 84)

            for employee in employees:

                employee_id = employee[0]
                employee_name = employee[1]
                working_hours = float(employee[2])
                allocated_hours = float(employee[3])

                available_hours = working_hours - allocated_hours

                print(
                    f"{employee_id:<8}"
                    f"{employee_name:<22}"
                    f"{working_hours:<18.2f}"
                    f"{allocated_hours:<18.2f}"
                    f"{available_hours:<18.2f}"
                )

            print("-" * 84)

    except Exception as e:
        print("\nError:", e)

    finally:
        cursor.close()
        connection.close()
