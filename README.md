# 🏎️ F1 Championship Tracker

A desktop application for tracking the 2025 Formula 1 season, including driver standings, constructor standings, race results, and sprint race support.

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite-orange.svg)

## 📸 Screenshots

### Main Menu
<img width="390" height="216" alt="image" src="https://github.com/user-attachments/assets/02d311bc-f139-405a-85f0-db00a394c634" />


### Drivers' Championship
<img width="832" height="480" alt="image" src="https://github.com/user-attachments/assets/3baac070-f31c-4667-bac8-9cef0d5786cd" />


### Constructors' Championship
<img width="413" height="273" alt="image" src="https://github.com/user-attachments/assets/3d8188ce-9566-4af5-9e8c-41b1b43a8873" />


### Race Results Overview
<img width="753" height="561" alt="image" src="https://github.com/user-attachments/assets/396b2471-4630-4282-be56-bbcdfbc9de5c" />


### Enter Race & Sprint Results
<img width="323" height="925" alt="image" src="https://github.com/user-attachments/assets/5ab9d8d3-99dd-41a5-b05e-092d8d2d016b" />


## ✨ Features

- **Driver Standings** – View the current drivers' championship with automatic points calculation and tie-breaking
- **Constructor Standings** – Track team standings based on combined driver points
- **Race Results** – View all 24 races of the 2025 season with completion status, winners, and sprint winners
- **Enter Results** – Input race and sprint results with support for all finishing statuses (Finished, Retired, DNS, DSQ)
- **Sprint Race Support** – Full support for sprint weekends with automatic detection of sprint events
- **Official Points System** – Uses the official F1 points system for both main races (25-18-15-12-10-8-6-4-2-1) and sprints (8-7-6-5-4-3-2-1)
- **Tie-Breaking** – Implements official F1 tie-breaking rules based on count of best finishes
- **Persistent Storage** – SQLite database stores all results locally

## 🏁 2025 Season Data

### Teams
- Red Bull Racing
- Mercedes
- Ferrari
- McLaren
- Aston Martin
- Alpine
- Williams
- RB (Visa Cash App RB)
- Sauber
- Haas

### Sprint Events
- Chinese Grand Prix
- Miami Grand Prix
- Belgian Grand Prix
- United States Grand Prix (Austin)
- São Paulo Grand Prix
- Qatar Grand Prix

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- Tkinter (usually included with Python)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/f1-championship-tracker.git
   cd f1-championship-tracker
   ```

2. Run the application:
   ```bash
   python f1_tracker.py
   ```

The database (`f1_tracker.db`) will be created automatically on first run with all 2025 season data pre-populated (Less results).

## 📖 Usage

### Viewing Standings
1. Click **Drivers' Standings** to see the current championship order
2. Click **Constructors' Standings** to see team rankings

### Viewing Race Results
1. Click **Race Results** to see all races
2. Completed races show the winner and sprint winner (if applicable)
3. Pending races are marked accordingly

### Entering Results
1. Click **Enter Race Results**
2. Select a race from the dropdown
3. Enter finishing positions P1-P20 for the main race
4. Select finishing status for each driver (Finished, Retired, DNS, DSQ)
5. Check "This event has a Sprint" for sprint weekends and enter P1-P8
6. Click **Save Results** to update standings
7. Use **Clear This Event** to reset a race's results

## 🗄️ Database Schema

```sql
-- Teams
CREATE TABLE constructors (
    team_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- Drivers
CREATE TABLE drivers (
    driver_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    team_id INTEGER NOT NULL,
    FOREIGN KEY(team_id) REFERENCES constructors(team_id)
);

-- Races
CREATE TABLE races (
    race_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    winner TEXT,
    completed INTEGER DEFAULT 0,
    round_number INTEGER
);

-- Main Race Results
CREATE TABLE results (
    race_id INTEGER NOT NULL,
    driver_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    points INTEGER NOT NULL,
    status TEXT DEFAULT 'Finished',
    PRIMARY KEY (race_id, driver_id)
);

-- Sprint Results
CREATE TABLE sprint_results (
    race_id INTEGER NOT NULL,
    driver_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    points INTEGER NOT NULL,
    PRIMARY KEY (race_id, driver_id)
);
```

## 🏆 Points System

### Main Race
| Position | Points |
|----------|--------|
| 1st      | 25     |
| 2nd      | 18     |
| 3rd      | 15     |
| 4th      | 12     |
| 5th      | 10     |
| 6th      | 8      |
| 7th      | 6      |
| 8th      | 4      |
| 9th      | 2      |
| 10th     | 1      |

### Sprint Race
| Position | Points |
|----------|--------|
| 1st      | 8      |
| 2nd      | 7      |
| 3rd      | 6      |
| 4th      | 5      |
| 5th      | 4      |
| 6th      | 3      |
| 7th      | 2      |
| 8th      | 1      |

## 🔧 Technical Details

- **GUI Framework**: Tkinter with ttk widgets for a modern look
- **Database**: SQLite3 for lightweight, file-based storage
- **Architecture**: Single-file application with modular functions for database operations, standings calculations, and GUI components
- **Tie-Breaking**: Implements official FIA tie-breaking by comparing count of highest finishing positions

## 🙏 Acknowledgments

- Formula 1® and F1® are registered trademarks of Formula One Licensing BV
- Driver and team data based on the 2025 F1 season
