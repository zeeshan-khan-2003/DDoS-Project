from flask import Flask, render_template, request, abort, redirect
import requests
import time

app = Flask(__name__)

DASHBOARD_URL = "http://127.0.0.1:5001/log"

def log_to_dashboard(request, **extra_data):
    """Helper function to log request info to the dashboard."""
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    
    log_data = {
        "ip": ip,
        "time": time.time(),
        "path": request.path,
        "user_agent": request.headers.get("User-Agent"),
        "honeypot_triggered": False,  # Default value
    }
    log_data.update(extra_data)

    try:
        requests.post(DASHBOARD_URL, json=log_data, timeout=0.5)
    except requests.exceptions.RequestException as e:
        # Log quietly to not disrupt the user experience
        print(f"Failed to send log data to dashboard: {e}")

@app.before_request
def log_request_info():
    # This now only prints locally, logging is handled by the routes
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    print(f"Received {request.method} request for {request.path} from {ip}")

@app.route('/')
def home():
    log_to_dashboard(request)
    return "Welcome to the Real Website!"

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        honeypot = request.form.get('honeypot')
        honeypot_triggered = bool(honeypot)

        # Log the login attempt
        log_to_dashboard(request, honeypot_triggered=honeypot_triggered)

        if honeypot_triggered:
            # Bot detected, deny access but don't give specific error
            error = "Invalid credentials."
        else:
            username = request.form.get('username')
            password = request.form.get('password')
            if username == 'user' and password == 'pass':
                return redirect('/home')
            else:
                error = "Invalid credentials."

    return render_template('login.html', error=error)

@app.route('/home')
def home_page():
    log_to_dashboard(request)
    return render_template("home.html")

@app.route('/profile')
def profile_page():
    log_to_dashboard(request)
    return render_template("profile.html")

@app.route('/search')
def search_page():
    query = request.args.get('q')
    results = []
    if query:
        results = [
            f"Search result 1 for '{query}'",
            f"Search result 2 related to '{query}'",
            f"Related article: Understanding '{query}'",
        ]
    
    # Log the search query to the dashboard
    log_to_dashboard(request, query=query)

    return render_template("search.html", results=results, query=query)

if __name__ == '__main__':
    app.run(port=5000, debug=True)