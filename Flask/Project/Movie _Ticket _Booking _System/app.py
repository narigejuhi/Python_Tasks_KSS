"""CineWave entry point. Run with: python app.py"""
from server import app, initialize_database

if __name__ == "__main__":
    initialize_database()
    print("\nCINEWAVE is running: http://127.0.0.1:5000")
    print("Default admin login: admin / admin123 (change before real deployment)\n")
    app.run(host="127.0.0.1", port=5000, debug=True)
