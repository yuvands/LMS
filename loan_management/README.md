# **Loan Management System \- Flask & MySQL**

This is a starter project for a Loan Management System built with Python (Flask) on the backend and HTML/Tailwind CSS on the frontend.

## **Project Structure**

loan\_management/  
├── app/  
│   ├── \_\_init\_\_.py     \# Flask app initialization, DB setup  
│   ├── routes.py       \# Flask routes (views)  
│   ├── templates/      \# HTML files  
│   │   ├── layout.html  
│   │   ├── index.html  
│   │   ├── login.html  
│   │   ├── register.html  
│   │   ├── dashboard\_customer.html  
│   │   ├── dashboard\_admin.html  
│   │   └── apply\_loan.html  
│   └── static/  
│       └── (empty)  
├── run.py                \# Main script to run the app  
├── config.py             \# Database URI, secret key  
├── requirements.txt      \# Python dependencies  
├── schema.sql            \# MySQL database schema  
├── er\_diagram.md         \# ERD in Mermaid syntax  
└── README.md             \# This file

## **Setup & Run**

1. **Create a Virtual Environment:**  
   python \-m venv venv  
   source venv/bin/activate  \# On Windows: venv\\Scripts\\activate

2. **Install Dependencies:**  
   pip install \-r requirements.txt

3. **Set up MySQL Database:**  
   * Ensure you have a MySQL server running.  
   * Create the database and user.  
     CREATE DATABASE loan\_system;  
     CREATE USER 'loan\_user'@'localhost' IDENTIFIED BY 'your\_strong\_password';  
     GRANT ALL PRIVILEGES ON loan\_system.\* TO 'loan\_user'@'localhost';  
     FLUSH PRIVILEGES;

   * Import the schema:  
     mysql \-u loan\_user \-p loan\_system \< schema.sql

4. **Create .env File:**  
   * In the root loan\_management/ directory, create a file named .env.  
   * Add your configuration:

SECRET\_KEY='a\_very\_secret\_random\_key\_for\_sessions'  
MYSQL\_HOST='localhost'  
MYSQL\_USER='loan\_user'  
MYSQL\_PASSWORD='your\_strong\_password'  
MYSQL\_DB='loan\_system'

5. **Run the Application:**  
   python run.py

   The application will be running at http://127.0.0.1:5000.

## **Features Implemented**

* **User Registration:** Creates a new user in Users and Customers.  
* **User Login:** Authenticates against Users, stores user\_id and role in the session.  
* **Role-Based Dashboards:** Redirects to /dashboard/admin or /dashboard/customer based on role.  
* **Loan Application:** A logged-in customer can fill out a form to create a new entry in LoanApplications.