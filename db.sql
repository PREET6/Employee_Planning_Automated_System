
-- ==================================================
-- DEVELOPER MANAGEMENT SYSTEM
-- PHASE 1: DATABASE CREATION
-- MySQL 8.0+
-- ==================================================

CREATE DATABASE IF NOT EXISTS developer_management_system;

USE developer_management_system;


-- ==================================================
-- TABLE 1: EMPLOYEES
-- Stores all team member details
-- ==================================================

CREATE TABLE employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    department VARCHAR(100),
    joining_date DATE,
    working_hours_per_day DECIMAL(4,2) DEFAULT 8.00,
    status ENUM('ACTIVE', 'INACTIVE') DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- ==================================================
-- TABLE 2: USERS
-- Stores login details and access roles
-- ==================================================

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT UNIQUE,
    username VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('ADMIN', 'EMPLOYEE') DEFAULT 'EMPLOYEE',
    status ENUM('ACTIVE', 'INACTIVE') DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (employee_id)
    REFERENCES employees(employee_id)
);


-- ==================================================
-- TABLE 3: PROJECT STAGES
-- Stores the four standard project levels
-- ==================================================

CREATE TABLE project_stages (
    stage_id INT AUTO_INCREMENT PRIMARY KEY,
    stage_name VARCHAR(50) NOT NULL UNIQUE,
    stage_order INT NOT NULL UNIQUE,
    duration_days INT NOT NULL DEFAULT 14
);


-- ==================================================
-- TABLE 4: PRIORITIES
-- Stores task priority levels
-- ==================================================

CREATE TABLE priorities (
    priority_id INT AUTO_INCREMENT PRIMARY KEY,
    priority_name VARCHAR(50) NOT NULL UNIQUE,
    priority_rank INT NOT NULL UNIQUE,
    description VARCHAR(255)
);


-- ==================================================
-- TABLE 5: AVAILABILITY TYPES
-- Stores different employee duty types
-- ==================================================

CREATE TABLE availability_types (
    availability_type_id INT AUTO_INCREMENT PRIMARY KEY,
    type_name VARCHAR(50) NOT NULL UNIQUE,
    default_impact_type ENUM('FULL', 'PARTIAL') NOT NULL,
    description VARCHAR(255)
);


-- ==================================================
-- TABLE 6: PROJECTS
-- Stores all company projects
-- ==================================================

CREATE TABLE projects (
    project_id INT AUTO_INCREMENT PRIMARY KEY,
    project_name VARCHAR(150) NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    current_stage_id INT,
    status ENUM(
        'DRAFT',
        'ACTIVE',
        'PAUSED',
        'COMPLETED',
        'CANCELLED'
    ) DEFAULT 'DRAFT',
    created_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (current_stage_id)
    REFERENCES project_stages(stage_id),

    FOREIGN KEY (created_by)
    REFERENCES users(user_id)
);


-- ==================================================
-- TABLE 7: PROJECT STAGE HISTORY
-- Records every project stage and its schedule
-- ==================================================

CREATE TABLE project_stage_history (
    stage_history_id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NOT NULL,
    stage_id INT NOT NULL,
    sequence_number INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status ENUM(
        'PLANNED',
        'ACTIVE',
        'COMPLETED',
        'SKIPPED'
    ) DEFAULT 'PLANNED',
    transition_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (project_id)
    REFERENCES projects(project_id),

    FOREIGN KEY (stage_id)
    REFERENCES project_stages(stage_id),

    UNIQUE (project_id, sequence_number),

    CHECK (end_date >= start_date)
);


-- ==================================================
-- TABLE 8: PROJECT STAGE BUFFER DAYS
-- Admin selects two buffer dates per stage
-- ==================================================

CREATE TABLE project_stage_buffer_days (
    buffer_id INT AUTO_INCREMENT PRIMARY KEY,
    stage_history_id INT NOT NULL,
    buffer_date DATE NOT NULL,
    buffer_type ENUM(
        'COMPLETION',
        'PLANNING'
    ) NOT NULL,
    remarks VARCHAR(255),

    FOREIGN KEY (stage_history_id)
    REFERENCES project_stage_history(stage_history_id),

    UNIQUE (stage_history_id, buffer_date),
    UNIQUE (stage_history_id, buffer_type)
);


-- ==================================================
-- TABLE 9: COMPANY HOLIDAYS
-- Stores additional company holidays
-- Saturdays and Sundays are handled separately
-- ==================================================

CREATE TABLE company_holidays (
    holiday_id INT AUTO_INCREMENT PRIMARY KEY,
    holiday_date DATE NOT NULL UNIQUE,
    holiday_name VARCHAR(150) NOT NULL
);


-- ==================================================
-- TABLE 10: EMPLOYEE AVAILABILITY
-- Stores leave and support duty information
-- ==================================================

CREATE TABLE employee_availability (
    availability_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    availability_type_id INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    unavailable_hours_per_day DECIMAL(4,2),
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (employee_id)
    REFERENCES employees(employee_id),

    FOREIGN KEY (availability_type_id)
    REFERENCES availability_types(availability_type_id),

    CHECK (end_date >= start_date),

    CHECK (
        unavailable_hours_per_day IS NULL
        OR unavailable_hours_per_day >= 0
    )
);


-- ==================================================
-- TABLE 11: TASKS
-- Stores all project tasks
-- ==================================================

CREATE TABLE tasks (
    task_id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NOT NULL,
    stage_history_id INT,
    priority_id INT NOT NULL,
    task_title VARCHAR(150) NOT NULL,
    description TEXT,
    due_date DATE,
    estimated_hours DECIMAL(7,2),
    status ENUM(
        'PENDING',
        'ASSIGNED',
        'IN_PROGRESS',
        'COMPLETED',
        'BLOCKED',
        'ON_HOLD',
        'CANCELLED'
    ) DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,

    FOREIGN KEY (project_id)
    REFERENCES projects(project_id),

    FOREIGN KEY (stage_history_id)
    REFERENCES project_stage_history(stage_history_id),

    FOREIGN KEY (priority_id)
    REFERENCES priorities(priority_id),

    CHECK (estimated_hours IS NULL OR estimated_hours >= 0)
);


-- ==================================================
-- TABLE 12: TASK ASSIGNMENTS
-- Connects employees with tasks
-- One task can have multiple employees
-- One employee can have multiple tasks
-- ==================================================

CREATE TABLE task_assignments (
    assignment_id INT AUTO_INCREMENT PRIMARY KEY,
    task_id INT NOT NULL,
    employee_id INT NOT NULL,
    assigned_by INT,
    planned_start_date DATE,
    planned_end_date DATE,
    allocated_hours DECIMAL(7,2) NOT NULL DEFAULT 0,
    allocated_hours_per_day DECIMAL(4,2),
    assignment_status ENUM(
        'PROPOSED',
        'APPROVED',
        'IN_PROGRESS',
        'COMPLETED',
        'CANCELLED'
    ) DEFAULT 'PROPOSED',
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (task_id)
    REFERENCES tasks(task_id),

    FOREIGN KEY (employee_id)
    REFERENCES employees(employee_id),

    FOREIGN KEY (assigned_by)
    REFERENCES users(user_id),

    CHECK (allocated_hours >= 0),

    CHECK (
        allocated_hours_per_day IS NULL
        OR allocated_hours_per_day >= 0
    ),

    CHECK (
        planned_end_date IS NULL
        OR planned_start_date IS NULL
        OR planned_end_date >= planned_start_date
    )
);


-- ==================================================
-- TABLE 13: TASK HISTORY
-- Tracks task changes and progress
-- ==================================================

CREATE TABLE task_history (
    history_id INT AUTO_INCREMENT PRIMARY KEY,
    task_id INT NOT NULL,
    changed_by INT,
    old_status VARCHAR(30),
    new_status VARCHAR(30),
    remarks TEXT,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (task_id)
    REFERENCES tasks(task_id),

    FOREIGN KEY (changed_by)
    REFERENCES users(user_id)
);


-- ==================================================
-- INDEXES FOR COMMON SEARCHES
-- ==================================================

CREATE INDEX idx_projects_status
ON projects(status);

CREATE INDEX idx_project_stage_status
ON project_stage_history(status);

CREATE INDEX idx_tasks_project
ON tasks(project_id);

CREATE INDEX idx_tasks_priority
ON tasks(priority_id);

CREATE INDEX idx_tasks_due_date
ON tasks(due_date);

CREATE INDEX idx_assignment_employee
ON task_assignments(employee_id, assignment_status);

CREATE INDEX idx_availability_employee_dates
ON employee_availability(employee_id, start_date, end_date);


-- ==================================================
-- INSERT INITIAL PROJECT STAGES
-- ==================================================

INSERT INTO project_stages
(stage_name, stage_order, duration_days)
VALUES
('DEV', 1, 14),
('ROLE BRANCH', 2, 14),
('STAGE', 3, 14),
('PROD', 4, 14);


-- ==================================================
-- INSERT TASK PRIORITIES
-- Lower rank number = higher priority
-- ==================================================

INSERT INTO priorities
(priority_name, priority_rank, description)
VALUES
('SEVERE-3', 1, 'Highest priority - emergency task'),
('HIGH', 2, 'Urgent task'),
('MEDIUM', 3, 'Normal priority task'),
('LOW', 4, 'Low priority task');


-- ==================================================
-- INSERT AVAILABILITY TYPES
-- ==================================================

INSERT INTO availability_types
(type_name, default_impact_type, description)
VALUES
('COMP_OFF', 'FULL', 'Compensatory leave'),
('SUPPORT_DUTY', 'PARTIAL', 'Employee assigned support duty'),
('NIGHT_SUPPORT', 'PARTIAL', 'Employee assigned night support'),
('OTHER_LEAVE', 'FULL', 'Other employee leave');


-- ==================================================
-- DATABASE CREATION COMPLETED
-- ==================================================
