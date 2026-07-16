import sqlite3
from pathlib import Path


def create_database(db_path: Path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS regions (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS technicians (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            skill_level TEXT NOT NULL DEFAULT 'Intermediate',
            region_id INTEGER REFERENCES regions(id)
        );

        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            industry TEXT,
            region_id INTEGER REFERENCES regions(id),
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL
        );

        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY,
            client_id INTEGER REFERENCES clients(id),
            technician_id INTEGER REFERENCES technicians(id),
            product_id INTEGER REFERENCES products(id),
            subject TEXT NOT NULL,
            description TEXT,
            category TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT,
            resolved_at TEXT
        );

        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY,
            client_id INTEGER REFERENCES clients(id),
            ticket_id INTEGER REFERENCES tickets(id),
            amount REAL NOT NULL,
            issued_at TEXT,
            paid_at TEXT
        );
    """)

    regions = [
        (1, "North"), (2, "South"), (3, "East"), (4, "West"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO regions VALUES (?, ?)", regions)

    techs = [
        (1, "Sarah Chen", "sarah.chen@example.com", "Senior", 1),
        (2, "Mike Johnson", "mike.johnson@example.com", "Senior", 2),
        (3, "Lisa Patel", "lisa.patel@example.com", "Senior", 3),
        (4, "James Wilson", "james.wilson@example.com", "Intermediate", 4),
        (5, "Emily Zhang", "emily.zhang@example.com", "Intermediate", 1),
        (6, "David Kim", "david.kim@example.com", "Intermediate", 3),
        (7, "Maria Garcia", "maria.garcia@example.com", "Senior", 2),
        (8, "Tom Baker", "tom.baker@example.com", "Junior", 4),
    ]
    cursor.executemany("INSERT OR IGNORE INTO technicians VALUES (?, ?, ?, ?, ?)", techs)

    clients = [
        (1, "Acme Corp", "Manufacturing", 1, "2025-06-01"),
        (2, "Globex Inc", "Finance", 2, "2025-06-15"),
        (3, "Initech", "Technology", 3, "2025-07-01"),
        (4, "Umbrella Corp", "Pharmaceutical", 1, "2025-07-15"),
        (5, "Wayne Enterprises", "Industrial", 4, "2025-08-01"),
        (6, "Stark Industries", "Defense", 2, "2025-08-15"),
        (7, "Cyberdyne Systems", "Technology", 3, "2025-09-01"),
        (8, "Soylent Corp", "Food", 1, "2025-09-15"),
        (9, "Hooli", "Technology", 4, "2025-10-01"),
        (10, "Massive Dynamic", "Research", 2, "2025-10-15"),
        (11, "Wonka Industries", "Food", 3, "2025-11-01"),
        (12, "Oscorp", "Research", 1, "2025-11-15"),
        (13, "LexCorp", "Industrial", 4, "2025-12-01"),
        (14, "Genco Pura", "Logistics", 2, "2025-12-15"),
        (15, "Dunder Mifflin", "Paper", 3, "2026-01-01"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO clients VALUES (?, ?, ?, ?, ?)", clients)

    products = [
        (1, "Server Rack X100", "Hardware", 12000.00),
        (2, "Cisco Catalyst 9300", "Network", 4500.00),
        (3, "Dell PowerEdge R750", "Hardware", 8500.00),
        (4, "Fortinet FortiGate 200F", "Security", 3200.00),
        (5, "VMware vSphere Standard", "Software", 1500.00),
        (6, "Microsoft 365 E5", "Software", 57.00),
        (7, "HP ProBook 450", "Hardware", 1200.00),
        (8, "Palo Alto PA-440", "Security", 5500.00),
        (9, "Juniper EX3400", "Network", 3800.00),
        (10, "Oracle Database EE", "Software", 9500.00),
        (11, "Synology RS1221+", "Hardware", 2100.00),
        (12, "CrowdStrike Falcon", "Security", 1800.00),
    ]
    cursor.executemany("INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?)", products)

    tickets = [
        (1, 1, 1, 1, "Server rack power supply failed", "Primary server rack PSU stopped functioning in data center", "Hardware", "High", "Resolved", "2026-01-05", "2026-01-06"),
        (2, 2, 2, 2, "Primary router outage", "Main router crashed affecting all office users", "Network", "Critical", "Resolved", "2026-01-05", "2026-01-05"),
        (3, 3, 3, 5, "ERP application crashes", "ERP system freezes during invoice generation", "Software", "Medium", "Resolved", "2026-01-06", "2026-01-08"),
        (4, 4, 4, 7, "Laptop keyboard replacement", "Employee laptop keyboard keys stopped working", "Hardware", "Low", "Resolved", "2026-01-07", "2026-01-09"),
        (5, 1, 5, 9, "VPN connectivity issues", "Remote workers unable to establish VPN connection", "Network", "High", "Resolved", "2026-01-08", "2026-01-08"),
        (6, 2, 7, 4, "Suspicious login attempts", "Multiple failed login attempts detected on admin portal", "Security", "High", "Resolved", "2026-01-08", "2026-01-10"),
        (7, 3, 6, 10, "Database connection pool exhausted", "Application unable to connect to database due to pool exhaustion", "Software", "Medium", "Resolved", "2026-01-09", "2026-01-10"),
        (8, 5, 4, 3, "Production DB server overheating", "Database server temperature critical in server room", "Hardware", "Critical", "Resolved", "2026-01-10", "2026-01-10"),
        (9, 6, 1, 9, "DNS resolution failures", "Office DNS resolution intermittent across all subnets", "Network", "High", "Resolved", "2026-01-11", "2026-01-12"),
        (10, 1, 2, 8, "Ransomware attempt blocked", "Email server detected and blocked ransomware attachment", "Security", "Critical", "Resolved", "2026-01-12", "2026-01-12"),
        (11, 2, 3, 6, "CRM mobile app sync failure", "CRM mobile application fails to sync with server", "Software", "Medium", "Resolved", "2026-01-13", "2026-01-15"),
        (12, 3, 4, 7, "Printer not responding", "Floor 3 network printer offline and unresponsive", "Hardware", "Low", "Resolved", "2026-01-14", "2026-01-16"),
        (13, 4, 5, 5, "Patch deployment failed", "Windows patch deployment failed on 50 workstations", "Software", "High", "Resolved", "2026-01-15", "2026-01-16"),
        (14, 5, 2, 2, "Office Wi-Fi intermittent", "West wing office experiencing wireless connectivity drops", "Network", "Medium", "Open", "2026-01-16", None),
        (15, 6, 3, 12, "Phishing campaign targeting finance", "Sophisticated phishing emails targeting finance department", "Security", "High", "Resolved", "2026-01-17", "2026-01-18"),
        (16, 1, 4, 7, "Monitor flickering after update", "Display firmware update caused monitor flickering issues", "Hardware", "Low", "Open", "2026-01-18", None),
        (17, 2, 5, 10, "Production DB migration rollback", "Failed migration requires immediate rollback to previous version", "Software", "Critical", "Resolved", "2026-01-19", "2026-01-19"),
        (18, 3, 6, 2, "Load balancer certificate expired", "SSL certificate on load balancer expired causing access errors", "Network", "High", "Resolved", "2026-01-20", "2026-01-21"),
        (19, 5, 3, 4, "User access audit for compliance", "Quarterly access audit required for SOX compliance", "Security", "Medium", "Resolved", "2026-01-21", "2026-01-23"),
        (20, 6, 4, 1, "Storage array performance degradation", "SAN storage array latency spiking during peak hours", "Hardware", "High", "Resolved", "2026-01-22", "2026-01-23"),
        (21, 4, 1, 9, "Branch office network outage", "Complete network outage at downtown branch office", "Network", "Critical", "Resolved", "2026-01-23", "2026-01-23"),
        (22, 1, 7, 6, "Legacy browser incompatibility", "Internal portal incompatible with legacy browser version", "Software", "Low", "Open", "2026-01-24", None),
        (23, 2, 8, 12, "SSL certificate renewal", "Main website SSL certificate due for renewal", "Security", "High", "Resolved", "2026-01-25", "2026-01-25"),
        (24, 3, 4, 7, "USB ports disabled on workstations", "Engineering workstations USB ports disabled after security update", "Hardware", "Medium", "Resolved", "2026-01-26", "2026-01-28"),
        (25, 5, 5, 5, "CI/CD pipeline build failures", "Build pipeline fails during automated testing phase", "Software", "High", "Resolved", "2026-01-27", "2026-01-28"),
        (26, 6, 6, 9, "FTP server access issue", "Legacy FTP server access configuration for new vendor", "Network", "Low", "Open", "2026-01-28", None),
        (27, 1, 1, 8, "Firewall rule audit and cleanup", "Annual firewall rules review and cleanup required", "Security", "High", "Resolved", "2026-01-29", "2026-01-30"),
        (28, 2, 4, 3, "Primary domain controller failure", "Primary DC hardware failure requiring immediate replacement", "Hardware", "Critical", "Resolved", "2026-01-30", "2026-01-30"),
        (29, 3, 7, 6, "Email delivery delays", "External email delivery delays to certain domains", "Software", "Medium", "Resolved", "2026-01-31", "2026-02-02"),
        (30, 4, 8, 2, "SD-WAN circuit flapping", "Primary SD-WAN link unstable and flapping", "Network", "High", "Resolved", "2026-02-01", "2026-02-01"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", tickets)

    invoices = [
        (1, 1, 1, 2500.00, "2026-01-10", "2026-01-20"),
        (2, 2, 2, 3500.00, "2026-01-10", "2026-01-25"),
        (3, 3, 3, 1500.00, "2026-01-15", None),
        (4, 4, 4, 400.00, "2026-01-15", "2026-01-28"),
        (5, 1, 5, 1800.00, "2026-01-20", "2026-02-01"),
        (6, 2, 6, 2200.00, "2026-01-20", "2026-02-05"),
        (7, 5, 8, 4500.00, "2026-01-25", "2026-02-10"),
        (8, 6, 9, 1600.00, "2026-01-25", "2026-02-08"),
        (9, 1, 10, 5000.00, "2026-01-30", "2026-02-15"),
        (10, 2, 11, 1200.00, "2026-01-30", None),
        (11, 4, 13, 2800.00, "2026-02-05", "2026-02-20"),
        (12, 6, 15, 1900.00, "2026-02-05", "2026-02-18"),
        (13, 2, 17, 3800.00, "2026-02-10", "2026-02-22"),
        (14, 3, 18, 2100.00, "2026-02-10", None),
        (15, 5, 19, 1500.00, "2026-02-15", "2026-02-28"),
        (16, 6, 20, 3200.00, "2026-02-15", "2026-03-01"),
        (17, 4, 21, 4200.00, "2026-02-20", "2026-03-05"),
        (18, 2, 23, 900.00, "2026-02-20", "2026-03-02"),
        (19, 5, 25, 1700.00, "2026-02-25", None),
        (20, 1, 27, 1300.00, "2026-02-25", "2026-03-08"),
    ]
    cursor.executemany("INSERT OR IGNORE INTO invoices VALUES (?, ?, ?, ?, ?, ?)", invoices)

    conn.commit()
    conn.close()
    print(f"Database created at {db_path} with 6 tables")


if __name__ == "__main__":
    db_path = Path(__file__).parent.parent / "data" / "explorer.db"
    create_database(db_path)
