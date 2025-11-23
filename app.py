from flask import (
    Flask,
    render_template_string,
    request,
    redirect,
    url_for,
    session,
    flash,
)
import sqlite3
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

DB_NAME = "clear_lettings.db"

app = Flask(__name__)

# ------------ LOGIN DETAILS ------------
USERNAME = "Mohamed"
PLAIN_PASSWORD = "clearlettings123"
PASSWORD_HASH = generate_password_hash(PLAIN_PASSWORD)

app.secret_key = "super-secret-key-clearlettings-2025"


# ------------ DATABASE HELPERS ------------

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Base tables
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tenants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            area TEXT,
            budget INTEGER,
            employment_status TEXT,
            move_in_date TEXT,
            status TEXT
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS landlords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            area TEXT,
            property_address TEXT,
            room_rent INTEGER,
            rooms_available INTEGER
        );
        """
    )

    # Extra columns for CRM features
    extra_cols = [
        "ALTER TABLE tenants ADD COLUMN source TEXT;",
        "ALTER TABLE tenants ADD COLUMN is_gold INTEGER DEFAULT 0;",
        "ALTER TABLE tenants ADD COLUMN notes TEXT;",
        "ALTER TABLE tenants ADD COLUMN created_at TEXT;",
        "ALTER TABLE landlords ADD COLUMN notes TEXT;",
        "ALTER TABLE landlords ADD COLUMN created_at TEXT;",
    ]
    for stmt in extra_cols:
        try:
            cur.execute(stmt)
        except sqlite3.OperationalError:
            # Column already exists, ignore
            pass

    conn.commit()
    conn.close()


# ------------ AUTH DECORATOR ------------

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


# ------------ LAYOUT HELPER ------------

LAYOUT_HTML = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>{{ title or "Clear Lettings CRM" }}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <!-- Bootstrap 5 -->
    <link
      href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
      rel="stylesheet"
      integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
      crossorigin="anonymous"
    >

    <style>
        body {
            background-color: #f3f4f6;
        }
        .navbar-brand {
            font-weight: 700;
            letter-spacing: 0.03em;
        }
        .badge-gold {
            background: linear-gradient(90deg, #facc15, #f97316);
            color: #111827;
        }
        .card-kpi {
            border-radius: 1rem;
        }
        .table thead th {
            background-color: #f9fafb;
        }
        .status-lead {
            background-color: #e0f2fe;
            color: #0369a1;
        }
        .status-viewing {
            background-color: #fef9c3;
            color: #854d0e;
        }
        .status-moved {
            background-color: #dcfce7;
            color: #166534;
        }
    </style>
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark bg-dark shadow-sm">
  <div class="container-fluid">
    <a class="navbar-brand" href="{{ url_for('dashboard') }}">Clear Lettings</a>
    <button class="navbar-toggler" type="button" data-bs-toggle="collapse"
      data-bs-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false"
      aria-label="Toggle navigation">
      <span class="navbar-toggler-icon"></span>
    </button>
    {% if session.get('user') %}
    <div class="collapse navbar-collapse" id="navbarNav">
      <ul class="navbar-nav me-auto mb-2 mb-lg-0">
        <li class="nav-item"><a class="nav-link {% if active=='dashboard' %}active{% endif %}" href="{{ url_for('dashboard') }}">Dashboard</a></li>
        <li class="nav-item"><a class="nav-link {% if active=='tenants' %}active{% endif %}" href="{{ url_for('list_tenants') }}">Tenants</a></li>
        <li class="nav-item"><a class="nav-link {% if active=='landlords' %}active{% endif %}" href="{{ url_for('list_landlords') }}">Landlords</a></li>
      </ul>
      <span class="navbar-text me-3 text-light small">
        Logged in as {{ session.get('user') }}
      </span>
      <a class="btn btn-outline-light btn-sm" href="{{ url_for('logout') }}">Logout</a>
    </div>
    {% endif %}
  </div>
</nav>

<div class="container my-4">
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <div class="alert alert-info">
          {% for m in messages %}
            <div>{{ m }}</div>
          {% endfor %}
        </div>
      {% endif %}
    {% endwith %}
    {{ inner|safe }}
</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
        integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIds2PgNf3cVfR5pG"
        crossorigin="anonymous"></script>
</body>
</html>
"""

def render_layout(inner_html, title=None, active=None):
    """Render full page with navbar + passed inner HTML."""
    return render_template_string(
        LAYOUT_HTML,
        inner=inner_html,
        title=title,
        active=active,
    )


# ------------ ROUTES ------------

@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


# ---- LOGIN ----

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("dashboard"))

    error = None
    if request.method == "POST":
        u = request.form.get("username", "").strip()
        p = request.form.get("password", "").strip()
        if u != USERNAME or not check_password_hash(PASSWORD_HASH, p):
            error = "Incorrect username or password."
        else:
            session["user"] = u
            flash("Welcome back, Mohamed 👋")
            return redirect(url_for("dashboard"))

    inner = render_template_string(
        """
        <div class="row justify-content-center">
          <div class="col-md-5">
            <div class="card shadow-sm border-0 mt-5">
              <div class="card-body p-4">
                <h3 class="card-title mb-3 text-center">Clear Lettings CRM</h3>
                <p class="text-muted text-center mb-4">Sign in to your dashboard</p>

                {% if error %}
                  <div class="alert alert-danger py-2">{{ error }}</div>
                {% endif %}

                <form method="post">
                  <div class="mb-3">
                    <label class="form-label">Username</label>
                    <input name="username" class="form-control" required autofocus>
                  </div>
                  <div class="mb-3">
                    <label class="form-label">Password</label>
                    <input name="password" type="password" class="form-control" required>
                  </div>
                  <button class="btn btn-dark w-100">Log In</button>
                </form>

                <p class="text-muted small mt-3">Hint: <strong>Mohamed / clearlettings123</strong></p>
              </div>
            </div>
          </div>
        </div>
        """,
        error=error,
    )
    # For login page we don't show nav links as active
    return render_layout(inner, title="Login", active=None)


@app.route("/logout")
@login_required
def logout():
    session.pop("user", None)
    flash("Logged out.")
    return redirect(url_for("login"))


# ---- DASHBOARD ----

@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM tenants")
    total_tenants = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM tenants WHERE status='Lead'")
    leads = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM tenants WHERE status='Viewing booked'")
    viewings = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM tenants WHERE status='Moved in'")
    moved_in = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM landlords")
    total_landlords = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM tenants WHERE is_gold=1")
    gold_tenants = cur.fetchone()[0]

    cur.execute("SELECT * FROM tenants ORDER BY id DESC LIMIT 5")
    latest_tenants = cur.fetchall()

    conn.close()

    inner = render_template_string(
        """
        <div class="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h2 class="mb-1">Dashboard</h2>
            <p class="text-muted mb-0">Snapshot of your Clear Lettings pipeline</p>
          </div>
        </div>

        <div class="row g-3 mb-4">
          <div class="col-md-4">
            <div class="card card-kpi shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted mb-1">Total tenants</p>
                <h3 class="mb-0">{{ total_tenants }}</h3>
                <span class="badge bg-secondary mt-2">Leads + viewings + move-ins</span>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card card-kpi shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted mb-1">Landlords</p>
                <h3 class="mb-0">{{ total_landlords }}</h3>
                <span class="badge bg-secondary mt-2">Property partners</span>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card card-kpi shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted mb-1">Gold tenants</p>
                <h3 class="mb-0">{{ gold_tenants }}</h3>
                <span class="badge badge-gold mt-2">Fully qualified & ready</span>
              </div>
            </div>
          </div>
        </div>

        <div class="row g-3 mb-4">
          <div class="col-md-4">
            <div class="card card-kpi shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted mb-1">Leads</p>
                <h3 class="mb-0">{{ leads }}</h3>
                <span class="badge bg-info mt-2">Top of funnel</span>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card card-kpi shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted mb-1">Viewings booked</p>
                <h3 class="mb-0">{{ viewings }}</h3>
                <span class="badge bg-warning mt-2 text-dark">Middle of funnel</span>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card card-kpi shadow-sm border-0">
              <div class="card-body">
                <p class="text-muted mb-1">Move-ins</p>
                <h3 class="mb-0">{{ moved_in }}</h3>
                <span class="badge bg-success mt-2">£300 deals</span>
              </div>
            </div>
          </div>
        </div>

        <div class="card shadow-sm border-0">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h5 class="mb-0">Latest tenants</h5>
              <a href="{{ url_for('list_tenants') }}" class="btn btn-sm btn-outline-secondary">View all</a>
            </div>
            {% if latest_tenants %}
            <div class="table-responsive">
              <table class="table table-sm align-middle">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Area</th>
                    <th>Budget</th>
                    <th>Status</th>
                    <th>Gold</th>
                    <th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  {% for t in latest_tenants %}
                  <tr>
                    <td>{{ t["name"] }}</td>
                    <td>{{ t["area"] or "-" }}</td>
                    <td>£{{ t["budget"] or "-" }}</td>
                    <td>
                      {% set s = t["status"] or "Lead" %}
                      {% if s == "Viewing booked" %}
                        <span class="badge status-viewing">{{ s }}</span>
                      {% elif s == "Moved in" %}
                        <span class="badge status-moved">{{ s }}</span>
                      {% else %}
                        <span class="badge status-lead">{{ s }}</span>
                      {% endif %}
                    </td>
                    <td>
                      {% if t["is_gold"] == 1 %}
                        <span class="badge badge-gold">Gold</span>
                      {% else %}
                        <span class="badge bg-light text-muted">Normal</span>
                      {% endif %}
                    </td>
                    <td>{{ t["source"] or "-" }}</td>
                  </tr>
                  {% endfor %}
                </tbody>
              </table>
            </div>
            {% else %}
            <p class="text-muted mb-0">No tenants yet. Start adding leads from WhatsApp, SpareRoom, OpenRent, etc.</p>
            {% endif %}
          </div>
        </div>
        """,
        total_tenants=total_tenants,
        total_landlords=total_landlords,
        gold_tenants=gold_tenants,
        leads=leads,
        viewings=viewings,
        moved_in=moved_in,
        latest_tenants=latest_tenants,
    )

    return render_layout(inner, title="Dashboard", active="dashboard")


# ---- TENANTS ----

@app.route("/tenants")
@login_required
def list_tenants():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tenants ORDER BY id DESC")
    tenants = cur.fetchall()
    conn.close()

    inner = render_template_string(
        """
        <div class="d-flex justify-content-between align-items-center mb-3">
          <div>
            <h2 class="mb-1">Tenants</h2>
            <p class="text-muted mb-0">All tenant leads in your pipeline</p>
          </div>
          <a href="{{ url_for('add_tenant') }}" class="btn btn-dark">Add tenant</a>
        </div>

        <div class="card shadow-sm border-0">
          <div class="card-body">
            <div class="table-responsive">
              <table class="table table-hover align-middle">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Area</th>
                    <th>Budget</th>
                    <th>Status</th>
                    <th>Gold</th>
                    <th>Source</th>
                    <th>Phone</th>
                  </tr>
                </thead>
                <tbody>
                  {% for t in tenants %}
                  <tr>
                    <td>{{ t["id"] }}</td>
                    <td>{{ t["name"] }}</td>
                    <td>{{ t["area"] or "-" }}</td>
                    <td>£{{ t["budget"] or "-" }}</td>
                    <td>{{ t["status"] or "Lead" }}</td>
                    <td>
                      {% if t["is_gold"] == 1 %}
                        <span class="badge badge-gold">Gold</span>
                      {% else %}
                        <span class="badge bg-light text-muted">Normal</span>
                      {% endif %}
                    </td>
                    <td>{{ t["source"] or "-" }}</td>
                    <td>{{ t["phone"] or "-" }}</td>
                  </tr>
                  {% endfor %}
                  {% if not tenants %}
                  <tr><td colspan="8" class="text-muted text-center">No tenants yet.</td></tr>
                  {% endif %}
                </tbody>
              </table>
            </div>
          </div>
        </div>
        """,
        tenants=tenants,
    )

    return render_layout(inner, title="Tenants", active="tenants")


@app.route("/tenants/add", methods=["GET", "POST"])
@login_required
def add_tenant():
    if request.method == "POST":
        name = request.form["name"].strip()
        phone = request.form.get("phone", "").strip()
        area = request.form.get("area", "").strip()
        budget_raw = request.form.get("budget", "").strip()
        employment_status = request.form.get("employment_status", "").strip()
        move_in_date = request.form.get("move_in_date", "").strip()
        status = request.form.get("status", "Lead").strip()
        source = request.form.get("source", "").strip()
        notes = request.form.get("notes", "").strip()
        is_gold = 1 if request.form.get("is_gold") == "on" else 0

        budget = int(budget_raw) if budget_raw.isdigit() else None
        created_at = datetime.utcnow().isoformat(timespec="seconds")

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO tenants
            (name, phone, area, budget, employment_status, move_in_date, status,
             source, is_gold, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                phone,
                area,
                budget,
                employment_status,
                move_in_date,
                status,
                source,
                is_gold,
                notes,
                created_at,
            ),
        )
        conn.commit()
        conn.close()

        flash("Tenant added.")
        return redirect(url_for("list_tenants"))

    inner = """
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h2 class="mb-0">Add tenant</h2>
          <a href="{{ url_for('list_tenants') }}" class="btn btn-outline-secondary">Back to list</a>
        </div>
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <form method="post">
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">Name</label>
                  <input class="form-control" name="name" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label">Phone / WhatsApp</label>
                  <input class="form-control" name="phone">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Preferred area</label>
                  <input class="form-control" name="area" placeholder="e.g. Barking, East London">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Budget (£ per month)</label>
                  <input class="form-control" name="budget" type="number" min="0">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Employment status</label>
                  <input class="form-control" name="employment_status" placeholder="full-time, student, etc.">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Move-in date</label>
                  <input class="form-control" name="move_in_date" placeholder="ASAP or 2025-12-01">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Status</label>
                  <select class="form-select" name="status">
                    <option value="Lead">Lead</option>
                    <option value="Viewing booked">Viewing booked</option>
                    <option value="Moved in">Moved in</option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label">Lead source</label>
                  <input class="form-control" name="source" placeholder="WhatsApp, SpareRoom, OpenRent, FB group">
                </div>
                <div class="col-12">
                  <label class="form-label">Notes</label>
                  <textarea class="form-control" name="notes" rows="3" placeholder="Important details, requirements, etc."></textarea>
                </div>
                <div class="col-12 form-check mt-2">
                  <input class="form-check-input" type="checkbox" id="is_gold" name="is_gold">
                  <label class="form-check-label" for="is_gold">
                    Mark as <strong>Gold tenant</strong>
                  </label>
                </div>
              </div>
              <button class="btn btn-dark mt-4">Save tenant</button>
            </form>
          </div>
        </div>
      </div>
    </div>
    """
    return render_layout(inner, title="Add tenant", active="tenants")


# ---- LANDLORDS ----

@app.route("/landlords")
@login_required
def list_landlords():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM landlords ORDER BY id DESC")
    landlords = cur.fetchall()
    conn.close()

    inner = render_template_string(
        """
        <div class="d-flex justify-content-between align-items-center mb-3">
          <div>
            <h2 class="mb-1">Landlords</h2>
            <p class="text-muted mb-0">Property partners and available rooms</p>
          </div>
          <a href="{{ url_for('add_landlord') }}" class="btn btn-dark">Add landlord</a>
        </div>

        <div class="card shadow-sm border-0">
          <div class="card-body">
            <div class="table-responsive">
              <table class="table table-hover align-middle">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Area</th>
                    <th>Address</th>
                    <th>Rent</th>
                    <th>Rooms</th>
                    <th>Phone</th>
                  </tr>
                </thead>
                <tbody>
                  {% for l in landlords %}
                  <tr>
                    <td>{{ l['id'] }}</td>
                    <td>{{ l['name'] }}</td>
                    <td>{{ l['area'] or '-' }}</td>
                    <td>{{ l['property_address'] or '-' }}</td>
                    <td>£{{ l['room_rent'] or '-' }}</td>
                    <td>{{ l['rooms_available'] or '-' }}</td>
                    <td>{{ l['phone'] or '-' }}</td>
                  </tr>
                  {% endfor %}
                  {% if not landlords %}
                  <tr><td colspan="7" class="text-muted text-center">No landlords yet.</td></tr>
                  {% endif %}
                </tbody>
              </table>
            </div>
          </div>
        </div>
        """,
        landlords=landlords,
    )

    return render_layout(inner, title="Landlords", active="landlords")


@app.route("/landlords/add", methods=["GET", "POST"])
@login_required
def add_landlord():
    if request.method == "POST":
        name = request.form["name"].strip()
        phone = request.form.get("phone", "").strip()
        area = request.form.get("area", "").strip()
        property_address = request.form.get("property_address", "").strip()
        room_rent_raw = request.form.get("room_rent", "").strip()
        rooms_available_raw = request.form.get("rooms_available", "").strip()
        notes = request.form.get("notes", "").strip()

        room_rent = int(room_rent_raw) if room_rent_raw.isdigit() else None
        rooms_available = int(rooms_available_raw) if rooms_available_raw.isdigit() else None
        created_at = datetime.utcnow().isoformat(timespec="seconds")

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO landlords
            (name, phone, area, property_address, room_rent, rooms_available, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                phone,
                area,
                property_address,
                room_rent,
                rooms_available,
                notes,
                created_at,
            ),
        )
        conn.commit()
        conn.close()

        flash("Landlord added.")
        return redirect(url_for("list_landlords"))

    inner = """
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h2 class="mb-0">Add landlord</h2>
          <a href="{{ url_for('list_landlords') }}" class="btn btn-outline-secondary">Back to list</a>
        </div>
        <div class="card shadow-sm border-0">
          <div class="card-body">
            <form method="post">
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">Name</label>
                  <input class="form-control" name="name" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label">Phone / WhatsApp</label>
                  <input class="form-control" name="phone">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Area</label>
                  <input class="form-control" name="area" placeholder="e.g. East London, Zones 2–4">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Property address</label>
                  <input class="form-control" name="property_address">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Typical room rent (£)</label>
                  <input class="form-control" name="room_rent" type="number">
                </div>
                <div class="col-md-6">
                  <label class="form-label">Rooms available</label>
                  <input class="form-control" name="rooms_available" type="number">
                </div>
                <div class="col-12">
                  <label class="form-label">Notes</label>
                  <textarea class="form-control" name="notes" rows="3" placeholder="House rules, preferences, ideal tenant, etc."></textarea>
                </div>
              </div>
              <button class="btn btn-dark mt-4">Save landlord</button>
            </form>
          </div>
        </div>
      </div>
    </div>
    """
    return render_layout(inner, title="Add landlord", active="landlords")


# ------------ RUN APP ------------

if __name__ == "__main__":
    import os

    init_db()
    port = int(os.environ.get("PORT", 5000))
    # debug=False for production
    app.run(host="0.0.0.0", port=port, debug=False)
