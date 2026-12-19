# CampusCore – Student Management System

CampusCore is a web-based Student Management System built using Python and Django. I developed this project to practise Django development and understand how authentication, database operations, and role-based access work together in a real application.

The application has two types of users: administrators and students. Administrators can manage student records through a dashboard, while students can log in to view their own profiles and change their passwords.

## What Can It Do?

### Administrator

- Log in through a separate administrator login page.
- View all registered students from the dashboard.
- Add new student records along with their login accounts.
- Edit and delete existing student records.
- Search students by name, roll number, or course.
- View individual student details.
- Check the total number of students, active students, and courses.
- Navigate through student records using pagination.

### Student

- Log in using an individual account.
- View personal profile and academic details.
- Check account status.
- Change account password.
- Log out securely.

## Technologies Used

- **Python** – Backend programming
- **Django** – Web application framework
- **HTML** – Page structure
- **CSS** – Styling and layout
- **SQLite** – Database
- **Git and GitHub** – Version control

## Project Structure

```text
CampusCore/
│
├── student_management/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── students/
│   ├── management/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   └── views.py
│
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/aryan09w-ops/CampusCore.git
cd CampusCore
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Required Packages

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_generated_django_secret_key
DEBUG=True
```

Generate your own Django secret key. Do not upload the `.env` file to GitHub.

### 6. Set Up the Database

```bash
python manage.py migrate
```

### 7. Create an Administrator Account

```bash
python manage.py createsuperuser
```

### 8. Start the Development Server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Screenshots
## Screenshots

### Admin Dashboard
![Admin Dashboard](screenshots/admin_dashboard.png)

### Student Directory
![Student Directory](screenshots/student_directory.png)

### Student Profile
![Student Profile](screenshots/student_profile.png)

### Add New Student
![Add New Student](screenshots/add_students.png)


## What I Learned

While building CampusCore, I worked with:

- Django models and database relationships.
- Forms and form validation.
- URL routing and views.
- User authentication and role-based access.
- Create, read, update, and delete operations.
- Django templates and static files.
- Version control using Git and GitHub.

## Future Improvements

- Deploying the application online.
- Adding automated tests.
- Improving dashboard reporting.
- Adding more student profile features.

## Author

Developed as a Python and Django portfolio project.