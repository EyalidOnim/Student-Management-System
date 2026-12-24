# Student Management System

A web-based **Student Management System** developed as an academic project for the Database Management System (DBMS) Laboratory course at the University of Creative Technology Chittagong (UCTC).

The system provides a centralized platform for managing student information, academic departments, attendance records, and user authentication through a structured relational database.

## Overview

The Student Management System is built using Python Flask as the backend framework and MySQL as the relational database management system. It incorporates role-based access control, secure authentication, automated attendance initialization, and application-level activity logging.

## Key Features

- **Student Management:** Add, view, update, and delete student records.
- **Department Management:** Maintain and organize academic department information.
- **Attendance Management:** Track and update student attendance records.
- **User Authentication:** Secure login, registration, and session management.
- **Role-Based Access Control:** Separate access permissions for students and faculty.
- **Password Security:** PBKDF2-SHA256 password hashing.
- **Activity Logging:** Record student profile creation, modification, and deletion activities.
- **Automated Attendance Initialization:** Automatically initialize attendance records when a new student is registered.
- **Administrative Dashboard:** Display real-time student, faculty, and department statistics.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Database | MySQL |
| ORM | Flask-SQLAlchemy |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Authentication | Flask-Login |
| Security | Werkzeug, PBKDF2-SHA256 |
| Database Administration | phpMyAdmin |
| Development Environment | Python Virtual Environment |

## Database Architecture

The system uses a relational database named `studentdbms`, consisting of the following primary tables:

| Table | Description |
|---|---|
| `student` | Stores student profile and academic information. |
| `department` | Maintains department information. |
| `attendence` | Stores student attendance records. |
| `user` | Manages user credentials and access roles. |
| `trig` | Maintains application activity and audit logs. |
| `test` | Supports system verification and testing. |

The database structure follows relational database principles and uses primary keys, unique constraints, foreign keys, and cascading operations to maintain data integrity.

## Security Implementation

- Role-Based Access Control (RBAC) for faculty and student accounts.
- Password hashing using PBKDF2-SHA256.
- Protected faculty routes using custom authentication decorators.
- Session-based user authentication.
- Application-level activity logging for student record operations.

## Project Structure

```text
Student-Management-System/
│
├── main.py
├── templates/
├── static/
├── database/
├── screenshots/
├── requirements.txt
├── README.md
└── .gitignore
```

*Note: The directory structure above is a suggested organization for the repository.*

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Student-Management-System.git
cd Student-Management-System
```

### 2. Create a Virtual Environment

```bash
python -m venv myenv
```

Activate the environment:

**Windows:**
```bash
myenv\Scripts\activate
```

**Linux / macOS:**
```bash
source myenv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Database

- Start your MySQL server.
- Create a database named `studentdbms`.
- Configure the database connection in the application.
- Import or execute the required database schema.

### 5. Run the Application

```bash
python main.py
```

Open the application in your browser using the local address displayed by Flask.

## Academic Information

**Project Title:** Student Management System

**Course Code:** CSE-318

**Course Title:** Database Management System Laboratory

**Department:** Computer Science and Engineering

**Institution:** University of Creative Technology Chittagong

**Semester:** Spring 2026

### Project Contributors

1. **Md. Eyalid Onim**
2. **Nafisa Binta Yusuf Inna**

### Project Supervisor

**Fariha Haq**  
Lecturer, Department of Computer Science and Engineering  
University of Creative Technology Chittagong

---

## License

This project was developed for academic and educational purposes.

---

**Built with Python, Flask, and MySQL.**
