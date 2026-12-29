"""Library Management System. Run: python app.py"""
from server import app

if __name__ == "__main__":
    print("\nLibrary running at http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
