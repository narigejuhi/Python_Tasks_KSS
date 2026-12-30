CINEWAVE — PROFESSIONAL MOVIE TICKET BOOKING DEMO
================================================

STACK
- Frontend: React + Vite + Framer Motion + Lucide icons
- Backend: Python Flask
- Database: MySQL (database name: cinewave)

FEATURES INCLUDED
- Premium dark CineWave UI retained; the hero headline has no trailing dot and
  a movie poster is shown on the right side.
- Search bar and Add Movie button are aligned together at the top of the movie list.
- Add/Edit Movie supports uploading a JPG, PNG or WEBP poster. Uploaded poster paths
  are saved in MySQL and reused on movie cards, details and booking history.
- Top bar filters by language; a movie can have several languages.
- Admin show date uses a calendar picker; showtime choices are 11 AM, 2 PM,
  6 PM and 9 PM, with a theatre name per show.
- Booking flow: select showtime -> select 1 to 6 tickets -> select exactly the
  same number of seats -> select payment method -> booking confirmation.
- Seat selection supports multiple seats up to the chosen ticket count. The UI
  shows selected-seat count and a live amount; the server validates the exact
  requested ticket count, rechecks availability and rejects duplicate bookings
  inside a MySQL transaction. The final amount is calculated server-side.
- Movie title/poster opens a movie information page. Booking title opens full
  booking details, including payment method and a Cancel Ticket action.
- My Bookings displays booked/cancelled status and ticket information.
- Included poster artwork: Pushpa 2, Narasimha and Darling image supplied with
  the project materials. Other titles use the premium fallback poster styling.

IMPORTANT PAYMENT NOTE
Payment options are a user-interface/demo selection only. This project does
not connect to a real payment gateway and does not charge money. Do not use it
for live ticket sales until a payment provider, webhook verification, customer
identity, authorization, and production security are implemented.

SETUP — WINDOWS / VS CODE
1. Extract this ZIP and open the CineWave folder in VS Code.
2. Create a virtual environment (PowerShell):
   py -m venv .venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
3. Install Python packages:
   python -m pip install -r requirements.txt
4. Create a file named .env in the project root (same folder as app.py) using
   .env.example as a template. Set MYSQL_PASSWORD to your own MySQL password.
   If your MySQL root account has no password, leave MYSQL_PASSWORD= blank.
   Change SECRET_KEY and ADMIN_PASSWORD before using outside a local demo.
5. Ensure MySQL Server is running. The database and tables are created
   automatically when app.py starts. Existing CineWave tables are migrated safely to add the payment_method and
   poster_url columns; existing movie and booking rows are retained.
6. Build the frontend (requires Node.js):
   cd frontend
   npm install
   npm run build
   cd ..
7. Start the app:
   python app.py
8. Open http://127.0.0.1:5000

DEFAULT LOCAL ADMIN LOGIN
Username: admin
Password: admin123
Change these using ADMIN_USERNAME and ADMIN_PASSWORD in your .env file.

ADD MULTIPLE SHOWTIMES FOR THE SAME MOVIE
Each Admin movie entry represents one movie show. To make multiple showtimes
available on the booking screen, add the same movie title/date once per show
and choose a different showtime for each entry. Select the desired time first,
then press Continue to move to ticket quantity. The customer can then select
only the showtimes that Admin has actually created and that still have seats.

RUN NOTES
- Do not copy .venv or frontend/node_modules between computers. Reinstall them
  using the commands above.
- The frontend source is in frontend/src. Run npm run build after any changes.
- The database password is intentionally not hardcoded in server.py. Configure
  it in the local .env file; do not share that file publicly.
