from modules.employees import (view_employees, add_employee, update_employee, delete_employee,
                               add_employee_availability,view_employee_availability, update_employee_availability)
from modules.projects import (add_project, view_projects, update_project, update_project_status, 
                              view_project_stage_history, add_stage_buffer_days, move_project_to_next_stage, 
                              view_employee_workload)

while True:
    print('\n-------Employee Management System-------\n')
    print("-----EMPLOYEE SECTION-----\n")
    print('1. View Employees')
    print('2. Add Employees')
    print('3. Update Employees')
    print('4. Delete Employees')
    print("\n-----PROJECT SECTION-----\n")
    print('5. Add Project')
    print('6. View Projects')
    print('7. Update Project')
    print('8. Update Project Status')
    print("\n-----STAGING SECTION-----\n")
    print('9. View Project Stage History')
    print('10. Select Stage Buffer Days')
    print("11. Move Project to Next Stage")
    print("\n-----WORKLOAD-----\n")
    print("12. View Employees Workload")
    print("13. Add Employee Availibility")
    print('14. View Employees Availability')
    print("15. Update Employee Availability")
    print('\n0. Exit')

    choice = input('\nEnter your choice: \n')
    if choice == '1':
        view_employees()

    elif choice == '2':
        add_employee()

    elif choice == '3':
        update_employee()

    elif choice == '4':
        delete_employee()
    
    elif choice == '5':
        add_project()

    elif choice == '6':
        view_projects()

    elif choice == '7':
            update_project()
    
    elif choice == '8':
        update_project_status()

    elif choice == '9':
        view_project_stage_history()

    elif choice == "10":
        add_stage_buffer_days()

    elif choice == "11":
        move_project_to_next_stage()

    elif choice == "12":
        view_employee_workload()

    elif choice == "13":
        add_employee_availability()

    elif choice == '14':
        view_employee_availability()

    elif choice == '15':
        update_employee_availability()

    elif choice == '0':
        print('Exiting the program.\n')
        break

    else:
        print('Invalid choice. Please try again.')
