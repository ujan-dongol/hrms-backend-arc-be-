# Human Resource Management System (HRMS) - Project Requirements

## Project Overview

**Scope:** Minimal but functional HRMS with essential features only

## 1. Detailed Feature Descriptions and Functional Requirements

### 1.1 User Authentication

**Purpose:** Secure access control with role-based permissions

**Functional Requirements:**

- Users(Admin) can register with email, password, full name, and employee ID
- Users(Employee) can log in using email and password
- System supports two roles: Admin and Employee
- JWT-based session management

**Admin Capabilities:**

- View all employees
- Access all reports and analytics
- Manage employee accounts (activate/deactivate)

**Employee Capabilities:**

- Manage own profile
- Access personal timelog and absence data

### 1.2 Timelog Management

**Purpose:** Track employee work hours through check-in/check-out system with break management

**Functional Requirements:**

- Employees can check-in at work start
- Employees can start/end breaks (pause/resume work time)
- Employees can check-out at work end
- System automatically calculates total hours worked per day (excluding break time)
- Only one active work session per employee at a time
- Multiple breaks allowed per day with individual tracking
- Employees can view their timelog history with break details
- System prevents check-in/check-out outside business hours (8 AM - 8 PM)
- Break duration tracking and total break time calculation

**Business Rules:**

- Minimum work day: 1 hour
- Maximum work day: 12 hours
- Standard work day: 8 hours
- Maximum break duration: 2 hours per break
- Maximum total break time per day: 3 hours
- Must be checked-in to start a break
- Cannot check-out while on break (must end break first)

### 1.3 Presence and Absence Tracking

**Purpose:** Monitor employee attendance and manage leave requests

**Functional Requirements:**

- Automatic presence marking based on timelog entries
- Manual absence request submission by employees
- Admin approval/rejection of absence requests
- Absence categories: Sick Leave, Personal Leave, Vacation
- Employees can view their attendance summary
- System shows present/absent status for each day

**Business Rules:**

- Employee is "Present" if they have checked-in for the day
- Employee is "Absent" if no check-in recorded and no approved absence request
- Absence requests must be submitted at least 24 hours in advance (except sick leave)

### 1.4 Basic Reporting

**Purpose:** Provide insights into employee attendance and work patterns

**Functional Requirements:**

- Daily summary report showing all employees' status
- Weekly summary with total hours worked per employee
- Individual employee reports (attendance rate, total hours)
- Export reports to CSV format
- Admin dashboard with key metrics

**Report Metrics:**

- Total hours worked
- Days present/absent
- Attendance percentage
- Average daily hours

---

## 2. User Stories

### Admin User Stories

**As an Admin, I want to:**

1. **Authentication & Access**

   - Log in to the system so I can access admin features
   - See a dashboard overview of all employees' current status

2. **Employee Management**

   - View a list of all employees and their basic information
   - See which employees are currently checked-in or out
   - Activate or deactivate employee accounts

3. **Absence Management**

   - Review pending absence requests from employees
   - Approve or reject absence requests with comments
   - View absence history for all employees

4. **Reporting & Analytics**
   - Generate daily attendance reports for all employees
   - View weekly summaries showing total hours worked by each employee
   - Export attendance data to CSV for external analysis
   - See attendance statistics (percentage, averages, trends)

### Employee User Stories

**As an Employee, I want to:**

1. **Authentication & Profile**

   - Log in to access my personal dashboard
   - Update my profile information (name, contact details)
   - Change my password securely

2. **Time Management**

   - Check-in when I arrive at work
   - Start a break when I need to pause work (lunch, personal break)
   - End my break and resume work
   - Check-out when I leave work
   - View my current status (checked-in, on break, checked-out)
   - See my daily and weekly hours worked (excluding break time)
   - View my break history and total break time per day

3. **Attendance & Leave**
   - Submit absence requests for upcoming days off
   - View the status of my absence requests (pending, approved, rejected)
   - See my attendance history and statistics
   - View my overall attendance rate

---

## 3. Suggested Data Models and Database Schema

### 3.1 Users Table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role ENUM('admin', 'employee') DEFAULT 'employee',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3.2 Timelogs Table

```sql
CREATE TABLE timelogs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    check_in_time TIMESTAMP NOT NULL,
    check_out_time TIMESTAMP NULL,
    total_hours DECIMAL(4,2) NULL,
    total_break_time DECIMAL(4,2) DEFAULT 0,
    net_work_hours DECIMAL(4,2) NULL, -- total_hours minus total_break_time
    date DATE NOT NULL,
    status ENUM('checked_in', 'on_break', 'checked_out') DEFAULT 'checked_in',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 3.3 Breaks Table

```sql
CREATE TABLE breaks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timelog_id INTEGER NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NULL,
    duration_minutes INTEGER NULL,
    break_type ENUM('lunch', 'personal', 'other') DEFAULT 'personal',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (timelog_id) REFERENCES timelogs(id)
);
```

### 3.4 Absence Requests Table

```sql
CREATE TABLE absence_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    absence_type ENUM('sick', 'personal', 'vacation') NOT NULL,
    reason TEXT,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    admin_comment TEXT NULL,
    approved_by INTEGER NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (approved_by) REFERENCES users(id)
);
```

---

## 4. API Endpoints

### 4.1 Authentication Endpoints

- **POST** `/api/auth/register`

  - Purpose: Register new employee
  - Parameters: `email, password, full_name, employee_id`
  - Returns: User data (excluding password)

- **POST** `/api/auth/login`

  - Purpose: User login
  - Parameters: `email, password`
  - Returns: JWT token and user data

- **POST** `/api/auth/logout`
  - Purpose: User logout
  - Headers: `Authorization: Bearer <token>`
  - Returns: Success message

### 4.2 User Management Endpoints

- **GET** `/api/users/profile`

  - Purpose: Get current user profile
  - Headers: `Authorization: Bearer <token>`
  - Returns: User profile data

- **PUT** `/api/users/profile`

  - Purpose: Update user profile
  - Headers: `Authorization: Bearer <token>`
  - Parameters: `full_name, email` (optional)
  - Returns: Updated user data

- **GET** `/api/users` (Admin only)
  - Purpose: Get all employees
  - Headers: `Authorization: Bearer <token>`
  - Returns: List of all employees

### 4.3 Timelog Endpoints

- **POST** `/api/timelogs/checkin`

  - Purpose: Check-in to work
  - Headers: `Authorization: Bearer <token>`
  - Returns: Timelog entry with check-in time

- **POST** `/api/timelogs/checkout`

  - Purpose: Check-out from work
  - Headers: `Authorization: Bearer <token>`
  - Returns: Updated timelog with total hours

- **GET** `/api/timelogs/my`

  - Purpose: Get user's timelog history
  - Headers: `Authorization: Bearer <token>`
  - Query params: `start_date, end_date` (optional)
  - Returns: List of user's timelogs

- **POST** `/api/timelogs/break/start`

  - Purpose: Start a break (pause work time)
  - Headers: `Authorization: Bearer <token>`
  - Parameters: `break_type` (optional)
  - Returns: Break entry with start time

- **POST** `/api/timelogs/break/end`

  - Purpose: End current break (resume work time)
  - Headers: `Authorization: Bearer <token>`
  - Returns: Updated break entry with duration

- **GET** `/api/timelogs/breaks/my`

  - Purpose: Get user's break history
  - Headers: `Authorization: Bearer <token>`
  - Query params: `date` (optional)
  - Returns: List of breaks for specified date or today

- **GET** `/api/timelogs/status`
  - Purpose: Get current check-in status
  - Headers: `Authorization: Bearer <token>`
  - Returns: Current status (checked-in/on-break/checked-out), time, and active break info
- **POST** `/api/absences`

  - Purpose: Submit absence request
  - Headers: `Authorization: Bearer <token>`
  - Parameters: `start_date, end_date, absence_type, reason`
  - Returns: Created absence request

- **GET** `/api/absences/my`

  - Purpose: Get user's absence requests
  - Headers: `Authorization: Bearer <token>`
  - Returns: List of user's absence requests

- **GET** `/api/absences` (Admin only)

  - Purpose: Get all absence requests
  - Headers: `Authorization: Bearer <token>`
  - Query params: `status` (optional)
  - Returns: List of absence requests

- **PUT** `/api/absences/:id/approve` (Admin only)
  - Purpose: Approve absence request
  - Headers: `Authorization: Bearer <token>`
  - Parameters: `admin_comment` (optional)
  - Returns: Updated absence request

### 4.4 Absence Management Endpoints

- **GET** `/api/reports/daily` (Admin only)

  - Purpose: Get daily attendance report
  - Headers: `Authorization: Bearer <token>`
  - Query params: `date` (optional, defaults to today)
  - Returns: Daily attendance summary

- **GET** `/api/reports/weekly` (Admin only)

  - Purpose: Get weekly hours report
  - Headers: `Authorization: Bearer <token>`
  - Query params: `week_start` (optional)
  - Returns: Weekly hours summary

- **GET** `/api/reports/employee/:id` (Admin only)
  - Purpose: Get individual employee report
  - Headers: `Authorization: Bearer <token>`
  - Query params: `start_date, end_date`
  - Returns: Employee attendance and hours data

---

## 5. Frontend UI Components and Pages

### 5.1 Authentication Pages

**Login Page (`/login`)**

- Email and password input fields
- "Remember me" checkbox
- Login button with loading state
- "Register" link for new users
- Error message display

**Register Page (`/register`)**

- Employee ID, email, full name, password fields
- Password confirmation field
- Register button
- Link back to login page
- Form validation and error messages

### 5.2 Employee Dashboard (`/dashboard`)

**Components:**

- **Current Status Card:** Shows check-in/out/break status, current time
- **Quick Actions:** Check-in/Check-out/Break start-end buttons
- **Today's Hours:** Display current day's worked hours and break time
- **Active Break Indicator:** Shows current break duration if on break
- **Week Summary:** Quick view of weekly hours and break patterns
- **Navigation:** Links to other sections

### 5.3 Timelog Management (`/timelogs`)

**Components:**

- **Check-in/Check-out Panel:** Large buttons for primary actions
- **Break Management Panel:** Start/End break buttons with break type selector
- **Current Status Display:** Shows work time vs break time for today
- **Timelog History Table:** Date, check-in time, break duration, check-out time, net work hours
- **Break Details Modal:** Detailed break history for any selected day
- **Date Range Filter:** Calendar inputs for filtering history
- **Export Button:** Download timelog data as CSV

### 5.4 Absence Management (`/absences`)

**Employee View:**

- **Request Form:** Date pickers, absence type dropdown, reason textarea
- **My Requests Table:** Date, type, status, admin comments
- **Status Badges:** Visual indicators for pending/approved/rejected

**Admin View (`/admin/absences`):**

- **Pending Requests Panel:** Requests awaiting approval
- **Approval Actions:** Approve/reject buttons with comment field
- **All Requests Table:** Filterable by status and employee

### 5.5 Admin Dashboard (`/admin/dashboard`)

**Components:**

- **Key Metrics Cards:** Total employees, present today, pending requests
- **Current Status Table:** All employees with real-time status
- **Quick Stats:** Attendance percentage, average hours
- **Recent Activity Feed:** Latest check-ins, requests

### 5.6 Reports Section (`/admin/reports`)

**Components:**

- **Report Type Selector:** Daily, weekly, individual tabs
- **Date Range Picker:** For filtering reports
- **Data Visualization:** Charts showing attendance trends
- **Export Options:** CSV download buttons
- **Report Tables:** Detailed data views

### 5.7 Common UI Components

- **Navigation Header:** Logo, user menu, logout option
- **Sidebar Navigation:** Menu items based on user role
- **Loading Spinners:** For async operations
- **Toast Notifications:** Success/error messages
- **Modal Dialogs:** For confirmations and forms
- **Data Tables:** Sortable, filterable tables with pagination

---

## 6. Non-Functional Requirements

### 6.1 Performance

- Page load time under 3 seconds
- API response time under 500ms for most endpoints
- Support up to 50 concurrent users
- Database queries optimized for small dataset (up to 100 employees)

### 6.2 Usability

- Responsive design for desktop and mobile devices
- Intuitive navigation with clear visual hierarchy
- Consistent UI patterns throughout the application
- Accessibility compliance (basic WCAG guidelines)
- Error messages should be clear and actionable

### 6.3 Security

- Password hashing using bcrypt
- JWT tokens with reasonable expiration (24 hours)
- Input validation on both frontend and backend
- SQL injection prevention through parameterized queries
- Role-based access control enforcement

### 6.4 Maintainability

- Clear code organization and commenting
- RESTful API design principles
- Component-based frontend architecture
- Environment-specific configuration files
- Basic error logging and handling

### 6.5 Reliability

- 99% uptime during business hours
- Data backup strategy (daily backups)
- Graceful error handling without system crashes
- Transaction support for critical operations

---
