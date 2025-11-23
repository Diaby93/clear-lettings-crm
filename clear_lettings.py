import sqlite3

DB_NAME = "clear_lettings.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()

    # Tenants table
    cur.execute("""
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
    """)

    # Landlords table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS landlords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            area TEXT,
            property_address TEXT,
            room_rent INTEGER,
            rooms_available INTEGER
        );
    """)

    conn.commit()
    conn.close()


def add_tenant():
    print("\n--- Add Tenant ---")
    name = input("Name: ").strip()
    phone = input("Phone/WhatsApp: ").strip()
    area = input("Preferred area: ").strip()
    budget = input("Budget (£ per month): ").strip()
    employment_status = input("Employment status: ").strip()
    move_in_date = input("Move-in date (e.g. 2025-12-01 or 'ASAP'): ").strip()
    status = input("Status (lead / viewing booked / moved in): ").strip()

    try:
        budget_int = int(budget) if budget else None
    except ValueError:
        print("⚠️ Budget must be a number. Saving as empty.")
        budget_int = None

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO tenants (name, phone, area, budget, employment_status, move_in_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, phone, area, budget_int, employment_status, move_in_date, status))
    conn.commit()
    conn.close()
    print("✅ Tenant saved.\n")


def list_tenants():
    print("\n--- Tenants ---")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, phone, area, budget, move_in_date, status FROM tenants ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No tenants yet.\n")
        return

    for row in rows:
        id_, name, phone, area, budget, move_in_date, status = row
        print(f"[{id_}] {name}")
        print(f"   Phone: {phone}")
        print(f"   Area: {area}")
        print(f"   Budget: £{budget if budget is not None else 'N/A'}")
        print(f"   Move-in: {move_in_date}")
        print(f"   Status: {status}")
        print("-" * 40)
    print()


def add_landlord():
    print("\n--- Add Landlord ---")
    name = input("Name: ").strip()
    phone = input("Phone/WhatsApp: ").strip()
    area = input("Area: ").strip()
    property_address = input("Property address: ").strip()
    room_rent = input("Room rent (£ per month): ").strip()
    rooms_available = input("Rooms available: ").strip()

    try:
        room_rent_int = int(room_rent) if room_rent else None
    except ValueError:
        print("⚠️ Rent must be a number. Saving as empty.")
        room_rent_int = None

    try:
        rooms_available_int = int(rooms_available) if rooms_available else None
    except ValueError:
        print("⚠️ Rooms available must be a number. Saving as empty.")
        rooms_available_int = None

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO landlords (name, phone, area, property_address, room_rent, rooms_available)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, phone, area, property_address, room_rent_int, rooms_available_int))
    conn.commit()
    conn.close()
    print("✅ Landlord saved.\n")


def list_landlords():
    print("\n--- Landlords ---")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, name, phone, area, property_address, room_rent, rooms_available
        FROM landlords
        ORDER BY id DESC
    """)
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("No landlords yet.\n")
        return

    for row in rows:
        id_, name, phone, area, property_address, room_rent, rooms_available = row
        print(f"[{id_}] {name}")
        print(f"   Phone: {phone}")
        print(f"   Area: {area}")
        print(f"   Address: {property_address}")
        print(f"   Room rent: £{room_rent if room_rent is not None else 'N/A'}")
        print(f"   Rooms available: {rooms_available if rooms_available is not None else 'N/A'}")
        print("-" * 40)
    print()


def main():
    init_db()

    while True:
        print("=== Clear Lettings Mini-DB ===")
        print("1) Add tenant")
        print("2) List tenants")
        print("3) Add landlord")
        print("4) List landlords")
        print("5) Quit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_tenant()
        elif choice == "2":
            list_tenants()
        elif choice == "3":
            add_landlord()
        elif choice == "4":
            list_landlords()
        elif choice == "5":
            print("Bye.")
            break
        else:
            print("Invalid option, try again.\n")


if __name__ == "__main__":
    main()
