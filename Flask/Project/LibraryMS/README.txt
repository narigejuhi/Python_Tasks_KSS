GRANTHALAYA — PREMIUM LIBRARY MANAGEMENT SYSTEM
================================================
Stack: Python / Flask / MongoDB Atlas / MongoEngine / React / Framer Motion

WHAT IS INCLUDED
----------------
- Premium responsive landing page and librarian login
- Animated library/book presentation and sliding navigation
- Dashboard with live collection statistics and recent activity
- Book catalogue, search, category search, availability and issued views
- Add, edit, soft-delete and restore books
- Issue / return workflow with 7-day loan period
- Automatic overdue fine calculation (default ₹5 per overdue day)
- Circulation history stored in MongoDB Atlas
- MongoDB connection/authentication error messages

RUN ON WINDOWS (VS CODE)
------------------------
1. Extract LibraryMS.zip.
2. Open the extracted LibraryMS folder in VS Code.
3. Create a virtual environment:
      py -m venv .venv
4. Activate it in PowerShell:
      .\.venv\Scripts\Activate.ps1
   If PowerShell blocks activation, run:
      Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
      .\.venv\Scripts\Activate.ps1
5. Install dependencies:
      python -m pip install --upgrade pip
      pip install -r requirements.txt
6. Copy .env.example and rename the copy to .env.
7. Edit .env and enter your REAL MongoDB Atlas connection string and a
   private admin password. Do not share .env or upload it to GitHub.
8. Start:
      python server.py
   or:
      python app.py
9. Open:
      http://127.0.0.1:5000

FIRST LOGIN
-----------
Default username: admin
Default password: change-this-password
Change ADMIN_PASSWORD in your local .env before using this app.

MONGODB ATLAS SETUP
-------------------
A. In MongoDB Atlas, open your project and create/select a database cluster.
B. Under Database Access, create a database user. This is NOT necessarily
   your MongoDB Atlas website login. Give it readWrite access to the database.
C. Under Network Access, add your current public IP address. For a temporary
   development test only, you may allow 0.0.0.0/0; this exposes the cluster
   to connection attempts from anywhere, so remove it and restrict access
   before production.
D. Press Connect -> Drivers -> Python and copy the mongodb+srv connection URI.
E. Replace <db_password> with the database user's password and add the
   database name before the query string, for example:
   mongodb+srv://DB_USER:ENCODED_PASSWORD@cluster-name.xxxxx.mongodb.net/LibraryDB?retryWrites=true&w=majority
F. Put that complete URI on the MONGO_URL line in your local .env.

IMPORTANT — PASSWORD CHARACTERS
-------------------------------
If your database password contains special characters, URL-encode the
PASSWORD portion of the URI (not the whole URI). Common examples:
  @ becomes %40
  # becomes %23
  / becomes %2F
  : becomes %3A
  + becomes %2B
  % becomes %25

The cluster hostname, username and password are specific to your Atlas
account. They are not included in this ZIP, so the sample URI cannot connect
until you replace the placeholders with your actual Atlas values.

DATABASE
--------
Database name in the sample URI: LibraryDB
Collections created automatically:
  books     — book catalogue and current issue status
  history   — issue/return activity and fines
  counters  — atomic book ID sequence

Existing collections named books and history are reused. Do not delete your
existing Atlas data. The app uses soft delete; deleted books can be restored.

SETTINGS
--------
In .env:
  LOAN_DAYS=7
  FINE_PER_DAY=5
  ADMIN_USERNAME=admin
  ADMIN_PASSWORD=change-this-password

TROUBLESHOOTING
---------------
"bad auth: authentication failed"
- Confirm the Database Access database username/password, not Atlas login.
- Re-enter the URI copied from Atlas.
- URL-encode special password characters.
- Ensure the database user has readWrite permission.

"ServerSelectionTimeoutError" / cannot connect
- Check internet and Atlas cluster status.
- Check Network Access IP allowlist.
- Confirm cluster hostname in MONGO_URL.

"ModuleNotFoundError"
- Activate .venv and run: pip install -r requirements.txt

If the browser says "Failed to fetch", look at the VS Code terminal first.
The terminal shows the actual backend error. The app needs internet access
for the Google Fonts and CDN-hosted React libraries.

SECURITY NOTES
--------------
- Never send your real .env file or publish it in a repository.
- Use a long unique SECRET_KEY and ADMIN_PASSWORD.
- This is a local development build. Before public deployment, add HTTPS,
  stronger user management/roles, rate limiting, backups and production
  hosting configuration.
