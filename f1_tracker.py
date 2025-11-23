import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# Database File Name
DB_NAME = "f1_tracker.db"

# F1 Points System
POINTS_TABLE = {
    1: 25,
    2: 18,
    3: 15,
    4: 12,
    5: 10,
    6: 8,
    7: 6,
    8: 4,
    9: 2,
    10: 1
}

SPRINT_POINTS_TABLE = {
    1: 8,
    2: 7,
    3: 6,
    4: 5,
    5: 4,
    6: 3,
    7: 2,
    8: 1
}

# Races with sprints for the 2025 season
SPRINT_EVENT_KEYWORDS = [
    "Chinese", "Miami", "United States", "Belgian", "Qatar", "São Paulo"
]

# Teams
TEAMS = [
    "Red Bull Racing",
    "Mercedes",
    "Ferrari",
    "McLaren",
    "Aston Martin",
    "Alpine",
    "Williams",
    "RB (Visa Cash App RB)",
    "Sauber",
    "Haas"
]

# Drivers and their teams
DRIVERS = [
    ("Max Verstappen", "Red Bull Racing"),
    ("Yuki Tsunoda", "Red Bull Racing"),
    ("Kimi Antonelli", "Mercedes"),
    ("George Russell", "Mercedes"),
    ("Charles Leclerc", "Ferrari"),
    ("Lewis Hamilton", "Ferrari"),
    ("Lando Norris", "McLaren"),
    ("Oscar Piastri", "McLaren"),
    ("Fernando Alonso", "Aston Martin"),
    ("Lance Stroll", "Aston Martin"),
    ("Franco Colapinto", "Alpine"),
    ("Pierre Gasly", "Alpine"),
    ("Alexander Albon", "Williams"),
    ("Carlos Sainz", "Williams"),
    ("Isack Hadjar", "RB (Visa Cash App RB)"),
    ("Liam Lawson", "RB (Visa Cash App RB)"),
    ("Nico Hülkenberg", "Sauber"),
    ("Gabriel Bortoleto", "Sauber"),
    ("Oliver Bearman", "Haas"),
    ("Esteban Ocon", "Haas"),
]

# Races for the 2025 season
RACES_2025 = [
    "Australian Grand Prix",
    "Chinese Grand Prix",
    "Japanese Grand Prix",
    "Bahrain Grand Prix",
    "Saudi Arabian Grand Prix",
    "Miami Grand Prix",
    "Emilia Romagna Grand Prix",
    "Monaco Grand Prix",
    "Spanish Grand Prix",
    "Canadian Grand Prix",
    "Austrian Grand Prix",
    "British Grand Prix",
    "Belgian Grand Prix",
    "Hungarian Grand Prix",
    "Dutch Grand Prix",
    "Italian Grand Prix",
    "Azerbaijan Grand Prix",
    "Singapore Grand Prix",
    "United States Grand Prix (Austin)",
    "Mexico City Grand Prix",
    "São Paulo Grand Prix",
    "Las Vegas Grand Prix",
    "Qatar Grand Prix",
    "Abu Dhabi Grand Prix",
]

# ------------------------------
# Database helpers
# ------------------------------

def get_conn():
    return sqlite3.connect(DB_NAME)


def setup_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS constructors 
        (
            team_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS drivers 
        (
            driver_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            team_id INTEGER NOT NULL,
            FOREIGN KEY(team_id) REFERENCES constructors(team_id)
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS races
        (
            race_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            winner TEXT,
            completed INTEGER DEFAULT 0,
            round_number INTEGER
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS results
        (
          race_id INTEGER NOT NULL,
          driver_id INTEGER NOT NULL,
          position INTEGER NOT NULL,
          points INTEGER NOT NULL,
          status TEXT DEFAULT 'Finished',
          PRIMARY KEY (race_id, driver_id),
          FOREIGN KEY (race_id) REFERENCES races(race_id),
          FOREIGN KEY(driver_id) REFERENCES drivers(driver_id)
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS sprint_results 
        (
            race_id INTEGER NOT NULL,
            driver_id INTEGER NOT NULL,
            position INTEGER NOT NULL,
            points INTEGER NOT NULL,
            PRIMARY KEY (race_id, driver_id),
            FOREIGN KEY(race_id) REFERENCES races(race_id),
            FOREIGN KEY(driver_id) REFERENCES drivers(driver_id)
        )
        """
    )

    conn.commit()
    conn.close()


def seed_if_empty():
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM constructors")
    if c.fetchone()[0] == 0:
        c.executemany("INSERT INTO constructors(name) VALUES (?)", [(t,) for t in TEAMS])

    c.execute("SELECT COUNT(*) FROM drivers")
    if c.fetchone()[0] == 0:
        c.execute("SELECT team_id, name FROM constructors")
        team_lookup = {name: tid for tid, name in c.fetchall()}
        to_insert = []
        for d_name, t_name in DRIVERS:
            team_id = team_lookup.get(t_name)
            if team_id is not None:
                to_insert.append((d_name, team_id))
        c.executemany("INSERT INTO drivers(name, team_id) VALUES (?, ?)", to_insert)

    c.execute("SELECT COUNT(*) FROM races")
    if c.fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO races(name, round_number) VALUES (?, ?)",
            [(r, i + 1) for i, r in enumerate(RACES_2025)]
        )
    else:
        for i, r in enumerate(RACES_2025):
            c.execute("UPDATE races SET round_number = ? WHERE name = ?", (i + 1, r))

    conn.commit()
    conn.close()

# ------------------------------
# Tie-break helpers (main race results only)
# ------------------------------

def tie_break_key_driver(conn, driver_id):
    c = conn.cursor()
    c.execute(
        """
        SELECT position, COUNT(*)
        FROM results
        WHERE driver_id = ? AND status = 'Finished'
        GROUP BY position
        """,
        (driver_id,),
    )
    freq = {pos: cnt for pos, cnt in c.fetchall()}
    return [freq.get(pos, 0) for pos in range(1, 21)]


def tie_break_key_team(conn, team_id):
    c = conn.cursor()
    c.execute(
        """
        SELECT r.position, COUNT(*)
        FROM results r
        JOIN drivers d ON d.driver_id = r.driver_id
        WHERE d.team_id = ? AND r.status = 'Finished'
        GROUP BY r.position
        """,
        (team_id,),
    )
    freq = {pos: cnt for pos, cnt in c.fetchall()}
    return [freq.get(pos, 0) for pos in range(1, 21)]

# ------------------------------
# Queries & calculations
# ------------------------------

def get_all_drivers(conn):
    c = conn.cursor()
    c.execute(
        """
        SELECT d.driver_id, d.name, ct.name as team
        FROM drivers d
        JOIN constructors ct ON d.team_id = ct.team_id
        ORDER BY d.name
        """
    )
    return c.fetchall()


def get_all_races(conn):
    c = conn.cursor()
    c.execute("SELECT race_id, name, winner, completed FROM races ORDER BY round_number")
    return c.fetchall()


def get_driver_standings(conn):
    c = conn.cursor()
    c.execute(
        """
        SELECT d.driver_id, d.name, ct.name AS team,
               COALESCE((
                 SELECT SUM(points) FROM (
                   SELECT points FROM results WHERE driver_id = d.driver_id
                   UNION ALL
                   SELECT points FROM sprint_results WHERE driver_id = d.driver_id
                 )
               ), 0) AS pts
        FROM drivers d
        JOIN constructors ct ON d.team_id = ct.team_id
        """
    )
    rows = c.fetchall()

    # Compute tiebreak vectors
    enriched = []
    for driver_id, name, team, pts in rows:
        tb = tie_break_key_driver(conn, driver_id)
        enriched.append((driver_id, name, team, pts, tb))

    # Sort: points desc, tiebreak list desc element-wise, then name asc
    def sort_key(item):
        _id, name, _team, pts, tb = item
        # negate tb to sort descending lexicographically
        return (-pts, tuple([-x for x in tb]), name.lower())

    enriched.sort(key=sort_key)

    # Assign positions handling ties by points and exact tb vector
    standings = []
    last_pts_tb = None
    pos = 0
    for idx, (driver_id, name, team, pts, tb) in enumerate(enriched):
        key = (pts, tuple(tb))
        if key != last_pts_tb:
            pos = idx + 1
            last_pts_tb = key
        standings.append((pos, name, team, pts))
    return standings


def get_constructor_standings(conn):
    c = conn.cursor()
    # list teams with points (race + sprint across drivers)
    c.execute(
        """
        SELECT ct.team_id, ct.name,
               COALESCE((
                 SELECT SUM(points) FROM (
                   SELECT r.points FROM results r WHERE r.driver_id IN (SELECT driver_id FROM drivers WHERE team_id = ct.team_id)
                   UNION ALL
                   SELECT s.points FROM sprint_results s WHERE s.driver_id IN (SELECT driver_id FROM drivers WHERE team_id = ct.team_id)
                 )
               ), 0) AS pts
        FROM constructors ct
        """
    )
    teams = c.fetchall()

    enriched = []
    for team_id, team_name, pts in teams:
        tb = tie_break_key_team(conn, team_id)
        enriched.append((team_id, team_name, pts, tb))

    def sort_key(item):
        _id, name, pts, tb = item
        return (-pts, tuple([-x for x in tb]), name.lower())

    enriched.sort(key=sort_key)

    standings = []
    last_key = None
    pos = 0
    for idx, (team_id, name, pts, tb) in enumerate(enriched):
        key = (pts, tuple(tb))
        if key != last_key:
            pos = idx + 1
            last_key = key
        standings.append((pos, name, pts))
    return standings


def get_results_for_race(conn, race_id):
    c = conn.cursor()
    c.execute(
        """
        SELECT r.position, d.name, r.points, r.status
        FROM results r
        JOIN drivers d ON d.driver_id = r.driver_id
        WHERE r.race_id = ?
        ORDER BY r.position ASC
        """,
        (race_id,),
    )
    return c.fetchall()


def get_sprint_results_for_race(conn, race_id):
    c = conn.cursor()
    c.execute(
        """
        SELECT s.position, d.name, s.points
        FROM sprint_results s
        JOIN drivers d ON d.driver_id = s.driver_id
        WHERE s.race_id = ?
        ORDER BY s.position ASC
        """,
        (race_id,),
    )
    return c.fetchall()


def sprint_winner_for_race(conn, race_id):
    c = conn.cursor()
    c.execute(
        """
        SELECT d.name
        FROM sprint_results s
        JOIN drivers d ON d.driver_id = s.driver_id
        WHERE s.race_id = ? AND s.position = 1
        """,
        (race_id,),
    )
    row = c.fetchone()
    return row[0] if row else None


def save_race_results(conn, race_id, ordered_driver_entries):
    c = conn.cursor()
    c.execute("DELETE FROM results WHERE race_id = ?", (race_id,))

    if not ordered_driver_entries:
        c.execute("UPDATE races SET winner = NULL, completed = 0 WHERE race_id = ?", (race_id,))
        conn.commit()
        return

    for pos, (driver_id, status) in enumerate(ordered_driver_entries, start=1):
        pts = POINTS_TABLE.get(pos, 0) if status == "Finished" else 0
        c.execute(
            "INSERT INTO results(race_id, driver_id, position, points, status) VALUES (?, ?, ?, ?, ?)",
            (race_id, driver_id, pos, pts, status),
        )

    # winner = first driver marked 'Finished'
    for driver_id, status in ordered_driver_entries:
        if status == "Finished":
            c.execute("SELECT name FROM drivers WHERE driver_id = ?", (driver_id,))
            winner_name = c.fetchone()[0]
            c.execute("UPDATE races SET winner = ?, completed = 1 WHERE race_id = ?", (winner_name, race_id))
            break
    else:
        c.execute("UPDATE races SET winner = NULL, completed = 0 WHERE race_id = ?", (race_id,))

    conn.commit()



def save_sprint_results(conn, race_id, ordered_driver_ids):
    c = conn.cursor()
    c.execute("DELETE FROM sprint_results WHERE race_id = ?", (race_id,))

    if not ordered_driver_ids:
        conn.commit()
        return

    for pos, driver_id in enumerate(ordered_driver_ids, start=1):
        pts = SPRINT_POINTS_TABLE.get(pos, 0)
        c.execute(
            "INSERT INTO sprint_results(race_id, driver_id, position, points) VALUES (?, ?, ?, ?)",
            (race_id, driver_id, pos, pts),
        )

    conn.commit()

# ------------------------------
# GUI helpers
# ------------------------------

def show_drivers_popup(root):
    conn = get_conn()
    standings = get_driver_standings(conn)
    conn.close()

    win = tk.Toplevel(root)
    win.title("Drivers Championship")

    tree = ttk.Treeview(win, columns=("pos", "driver", "team", "pts"), show="headings")
    tree.heading("pos", text="Pos")
    tree.heading("driver", text="Driver")
    tree.heading("team", text="Team")
    tree.heading("pts", text="Points")
    tree.column("pos", width=50, anchor=tk.CENTER)
    tree.column("driver", width=200)
    tree.column("team", width=180)
    tree.column("pts", width=80, anchor=tk.CENTER)

    for pos, name, team, pts in standings:
        tree.insert("", tk.END, values=(pos, name, team, pts))

    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


def show_constructors_popup(root):
    conn = get_conn()
    standings = get_constructor_standings(conn)
    conn.close()

    win = tk.Toplevel(root)
    win.title("Constructors Championship")

    tree = ttk.Treeview(win, columns=("pos", "team", "pts"), show="headings")
    tree.heading("pos", text="Pos")
    tree.heading("team", text="Team")
    tree.heading("pts", text="Points")
    tree.column("pos", width=50, anchor=tk.CENTER)
    tree.column("team", width=260)
    tree.column("pts", width=80, anchor=tk.CENTER)

    for pos, team, pts in standings:
        tree.insert("", tk.END, values=(pos, team, pts))

    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


def show_race_results_popup(root):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT race_id, name, winner, completed FROM races ORDER BY round_number")
    races = c.fetchall()
    sprint_winners = {rid: (sprint_winner_for_race(conn, rid) or "") for rid, *_ in races}
    conn.close()

    win = tk.Toplevel(root)
    win.title("Race Results")

    tree = ttk.Treeview(win, columns=("round", "race", "status", "winner", "sprint_winner"), show="headings")
    tree.heading("round", text="#")
    tree.heading("race", text="Race")
    tree.heading("status", text="Status")
    tree.heading("winner", text="Winner")
    tree.heading("sprint_winner", text="Sprint Winner")
    tree.column("round", width=40, anchor=tk.CENTER)
    tree.column("race", width=280)
    tree.column("status", width=90, anchor=tk.CENTER)
    tree.column("winner", width=160)
    tree.column("sprint_winner", width=160)

    for idx, (race_id, name, winner, completed) in enumerate(races, start=1):
        status = "Completed" if completed else "Pending"
        tree.insert("", tk.END, values=(idx, name, status, winner or "", sprint_winners.get(race_id, "")))

    tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)


def enter_results_popup(root):
    conn = get_conn()
    races = get_all_races(conn)
    drivers = get_all_drivers(conn)
    conn.close()

    race_id_by_name = {name: rid for rid, name, _, _ in races}
    driver_name_by_id = {did: name for did, name, _ in drivers}

    win = tk.Toplevel(root)
    win.title("Enter Race & Sprint Results")

    frm = ttk.Frame(win)
    frm.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    ttk.Label(frm, text="Select Race:").grid(row=0, column=0, sticky=tk.W)
    race_combo = ttk.Combobox(frm, state="readonly", width=40,
                              values=[name for _, name, _, _ in races])
    race_combo.grid(row=0, column=1, sticky=tk.W, pady=5)

    # Main race positions 1..20
    ttk.Label(frm, text="Main Race (P1–P20):", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(6,2))
    race_rows_frame = ttk.Frame(frm)
    race_rows_frame.grid(row=2, column=0, columnspan=2, sticky=tk.W)

    pos_combos = []
    driver_values = [name for _, name, _ in drivers]
    statuses = ["Finished", "Retired", "DNS", "DSQ"]
    for i in range(20):
        ttk.Label(race_rows_frame, text=f"P{i + 1}").grid(row=i, column=0, padx=(0, 8), pady=2, sticky=tk.E)
        cb_driver = ttk.Combobox(race_rows_frame, values=driver_values, state="readonly", width=25)
        cb_driver.grid(row=i, column=1, pady=2, sticky=tk.W)
        cb_status = ttk.Combobox(race_rows_frame, values=statuses, state="readonly", width=10)
        cb_status.set("Finished")
        cb_status.grid(row=i, column=2, pady=2, padx=(5, 0), sticky=tk.W)
        pos_combos.append((cb_driver, cb_status))

    # Sprint section
    has_sprint = tk.BooleanVar(value=False)
    ttk.Checkbutton(frm, text="This event has a Sprint", variable=has_sprint).grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 2))

    sprint_label = ttk.Label(frm, text="Sprint (P1–P8):", font=("Segoe UI", 10, "bold"))
    sprint_rows_frame = ttk.Frame(frm)

    sprint_combos = []
    for i in range(8):
        ttk.Label(sprint_rows_frame, text=f"P{i+1}").grid(row=i, column=0, padx=(0, 8), pady=2, sticky=tk.E)
        cb = ttk.Combobox(sprint_rows_frame, values=driver_values, state="readonly", width=30)
        cb.grid(row=i, column=1, pady=2, sticky=tk.W)
        sprint_combos.append(cb)

    def toggle_sprint_ui(*_):
        if has_sprint.get():
            sprint_label.grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(6,2))
            sprint_rows_frame.grid(row=5, column=0, columnspan=2, sticky=tk.W)
        else:
            sprint_label.grid_remove()
            sprint_rows_frame.grid_remove()
            for cb in sprint_combos:
                cb.set("")

    has_sprint.trace_add('write', toggle_sprint_ui)
    toggle_sprint_ui()

    # Buttons
    btns = ttk.Frame(frm)
    btns.grid(row=6, column=0, columnspan=2, pady=(10, 0))

    def is_known_sprint_event(name: str) -> bool:
        lower = name.lower()
        return any(key.lower() in lower for key in SPRINT_EVENT_KEYWORDS)

    def load_existing_if_any(event=None):
        selected_race = race_combo.get()
        if not selected_race:
            return
        rid = race_id_by_name[selected_race]
        cconn = get_conn()
        # Main results
        rows = get_results_for_race(cconn, rid)
        for cb_driver, cb_status in pos_combos:
            cb_driver.set("")
            cb_status.set("Finished")
        for position, dname, _pts, status in rows:
            if 1 <= position <= 20:
                cb_driver, cb_status = pos_combos[position - 1]
                cb_driver.set(dname)
                cb_status.set(status or "Finished")
        # Sprint results
        srows = get_sprint_results_for_race(cconn, rid)
        cconn.close()
        if srows:
            has_sprint.set(True)
            for cb in sprint_combos:
                cb.set("")
            for position, dname, _pts in srows:
                if 1 <= position <= 8:
                    sprint_combos[position-1].set(dname)
        else:
            # auto-tick based on known sprint list
            has_sprint.set(is_known_sprint_event(selected_race))

    race_combo.bind("<<ComboboxSelected>>", load_existing_if_any)

    def on_clear():
        if not race_combo.get():
            messagebox.showwarning("No race", "Please select a race first.")
            return
        rid = race_id_by_name[race_combo.get()]
        conn2 = get_conn()
        save_race_results(conn2, rid, [])
        save_sprint_results(conn2, rid, [])
        conn2.close()
        for cb in pos_combos + sprint_combos:
            cb.set("")
        has_sprint.set(False)
        messagebox.showinfo("Cleared", "All results for this event have been cleared.")

    def on_save():
        selected_race = race_combo.get()
        if not selected_race:
            messagebox.showwarning("No race", "Please select a race.")
            return
        rid = race_id_by_name[selected_race]

        # Main race — collect P1..P20 (allow trailing empties; require no duplicates among non-empty)
        chosen_entries = [(cb_driver.get(), cb_status.get()) for cb_driver, cb_status in pos_combos]
        while chosen_entries and chosen_entries[-1][0] == "":
            chosen_entries.pop()

        non_empty = [name for name, _ in chosen_entries if name]
        if len(non_empty) != len(set(non_empty)):
            messagebox.showerror("Duplicate driver", "Each main race position must be a different driver.")
            return

        name_to_id = {name: did for did, name, _ in drivers}
        ordered_driver_ids = [(name_to_id[name], status) for name, status in chosen_entries if name]

        conn2 = get_conn()
        if ordered_driver_ids:
            save_race_results(conn2, rid, ordered_driver_ids)
        else:
            save_race_results(conn2, rid, [])

        # Sprint
        if has_sprint.get():
            sprint_names = [cb.get() for cb in sprint_combos]
            while sprint_names and sprint_names[-1] == "":
                sprint_names.pop()
            if sprint_names:
                non_empty = [n for n in sprint_names if n]
                if len(non_empty) != len(set(non_empty)):
                    conn2.close()
                    messagebox.showerror("Duplicate driver", "Each sprint position must be a different driver.")
                    return
                sprint_ids = [name_to_id[name] for name in sprint_names if name]
                save_sprint_results(conn2, rid, sprint_ids)
            else:
                save_sprint_results(conn2, rid, [])
        else:
            save_sprint_results(conn2, rid, [])

        conn2.close()
        messagebox.showinfo("Saved", "Event results saved and standings updated.")

    ttk.Button(btns, text="Save Results", command=on_save).grid(row=0, column=0, padx=5)
    ttk.Button(btns, text="Clear This Event", command=on_clear).grid(row=0, column=1, padx=5)

# ------------------------------
# App init & main window
# ------------------------------

def main():
    setup_db()
    seed_if_empty()

    root = tk.Tk()
    root.title("F1 Championship Tracker")

    style = ttk.Style()
    style.configure("TButton", padding=4, font=("Segoe UI", 10))
    style.configure("TLabel", font=("Segoe UI", 10))

    container = ttk.Frame(root, padding=12)
    container.pack(fill=tk.BOTH, expand=True)

    # Title
    ttk.Label(
        container,
        text="F1 Championship Tracker",
        font=("Segoe UI Semibold", 14)
    ).pack(pady=(10, 16))

    # Button grid
    btns = ttk.Frame(container)
    btns.pack(anchor="center", pady=10)

    ttk.Button(
        btns, text="Drivers' Standings",
        width=22,
        command=lambda: show_drivers_popup(root)
    ).grid(row=0, column=0, padx=6, pady=6)

    ttk.Button(
        btns, text="Constructors' Standings",
        width=22,
        command=lambda: show_constructors_popup(root)
    ).grid(row=0, column=1, padx=6, pady=6)

    ttk.Button(
        btns, text="Race Results",
        width=22,
        command=lambda: show_race_results_popup(root)
    ).grid(row=1, column=0, padx=6, pady=6)

    ttk.Button(
        btns, text="Enter Race Results",
        width=22,
        command=lambda: enter_results_popup(root)
    ).grid(row=1, column=1, padx=6, pady=6)


    root.mainloop()



if __name__ == "__main__":
    main()
