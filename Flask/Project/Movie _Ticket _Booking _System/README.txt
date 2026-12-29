CINEWAVE — Premium Movie Ticket Booking Demo
============================================

STACK
- Frontend: React + Vite + Framer Motion + Lucide icons
- Backend: Python Flask
- Database: MySQL (database name: cinewave)

This upgrades the uploaded CineBook project. It keeps the Flask/MySQL booking
API and adds a React + Framer Motion premium UI. The booking flow stores bookings
in MySQL and prevents concurrent booking of the same seat using a database row
lock. Payment is DEMO confirmation only; no real money is charged.

SETUP — WINDOWS / VS CODE
1. Extract this ZIP and open the CineWave folder in VS Code.
2. Create and activate virtual environment (PowerShell):
   py -m venv .venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
3. Install Python packages:
   python -m pip install -r requirements.txt
4. Configure MySQL. Ensure the local MySQL server is running. Database name is
   cinewave; app.py creates the database and required tables automatically.
   Set your MySQL password before running, for example:
   $env:MYSQL_PASSWORD="YOUR_MYSQL_ROOT_PASSWORD"
   If your MySQL root account has no password, leave MYSQL_PASSWORD unset.
5. Build React frontend (requires Node.js and internet for npm packages):
   cd frontend
   npm install
   npm run build
   cd ..
6. Start the app:
   python app.py
7. Open http://127.0.0.1:5000

DEFAULT LOCAL ADMIN LOGIN
Username: admin
Password: admin123
Change these with ADMIN_USERNAME and ADMIN_PASSWORD environment variables
before using beyond a local demo.

ADD MOVIES
Sign in and click “Add a movie”. Enter title, genre, language, show date/time,
price and total seats. Movie/show records and bookings are stored in MySQL.

NOTES
- If Workbench already has a database named cinewave, the app uses it.
- Existing unrelated tables in cinewave are not deleted.
- City selector is currently a UI selection; multi-city/theatre inventory needs
  theatre/show-specific database tables and admin workflows.
- Real payment gateway, customer registration, OTP, and QR validation are not
  connected in this demo.
