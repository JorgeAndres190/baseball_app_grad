import pandas as pd
import sqlite3
from pathlib import Path

# Create connection
db_path = Path(__file__).parent / "baseball.db"
if db_path.exists():
    db_path.unlink()  # Remove existing database

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Read CSV files
batting_df = pd.read_csv("batting.csv")
people_df = pd.read_csv("people.csv")
teams_df = pd.read_csv("teams.csv")

# Create people table with proper types and primary key
cursor.execute("""
    CREATE TABLE people (
        playerID TEXT PRIMARY KEY,
        birthYear INTEGER,
        birthMonth INTEGER,
        birthDay INTEGER,
        birthCity TEXT,
        birthCountry TEXT,
        birthState TEXT,
        deathYear INTEGER,
        deathMonth INTEGER,
        deathDay INTEGER,
        deathCountry TEXT,
        deathState TEXT,
        deathCity TEXT,
        nameFirst TEXT,
        nameLast TEXT,
        nameGiven TEXT,
        weight INTEGER,
        height INTEGER,
        bats TEXT,
        throws TEXT,
        debut TEXT,
        bbrefID TEXT,
        finalGame TEXT,
        retroID TEXT
    )
""")

# Create teams table with composite primary key
cursor.execute("""
    CREATE TABLE teams (
        yearID INTEGER,
        teamID TEXT,
        lgID TEXT,
        franchID TEXT,
        divID TEXT,
        Rank INTEGER,
        G INTEGER,
        Ghome INTEGER,
        W INTEGER,
        L INTEGER,
        DivWin TEXT,
        WCWin TEXT,
        LgWin TEXT,
        WSWin TEXT,
        R INTEGER,
        AB INTEGER,
        H INTEGER,
        "2B" INTEGER,
        "3B" INTEGER,
        HR INTEGER,
        BB INTEGER,
        SO INTEGER,
        SB INTEGER,
        CS INTEGER,
        HBP INTEGER,
        SF INTEGER,
        RA INTEGER,
        ER INTEGER,
        ERA REAL,
        CG INTEGER,
        SHO INTEGER,
        SV INTEGER,
        IPouts INTEGER,
        HA INTEGER,
        HRA INTEGER,
        BBA INTEGER,
        SOA INTEGER,
        E INTEGER,
        DP INTEGER,
        FP REAL,
        name TEXT,
        park TEXT,
        attendance INTEGER,
        BPF INTEGER,
        PPF INTEGER,
        teamIDBR TEXT,
        teamIDlahman45 TEXT,
        teamIDretro TEXT,
        PRIMARY KEY (yearID, teamID)
    )
""")

# Create batting table with composite primary key and foreign keys
cursor.execute("""
    CREATE TABLE batting (
        playerID TEXT,
        yearID INTEGER,
        stint INTEGER,
        teamID TEXT,
        lgID TEXT,
        G INTEGER,
        AB INTEGER,
        R INTEGER,
        H INTEGER,
        "2B" INTEGER,
        "3B" INTEGER,
        HR INTEGER,
        RBI INTEGER,
        SB INTEGER,
        CS INTEGER,
        BB INTEGER,
        SO INTEGER,
        IBB INTEGER,
        HBP INTEGER,
        SH INTEGER,
        SF INTEGER,
        GIDP INTEGER,
        PRIMARY KEY (playerID, yearID, stint),
        FOREIGN KEY (playerID) REFERENCES people(playerID),
        FOREIGN KEY (yearID, teamID) REFERENCES teams(yearID, teamID)
    )
""")

# Insert data with appropriate type conversions
# People table
people_data = people_df[['playerID', 'birthYear', 'birthMonth', 'birthDay', 'birthCity', 
                         'birthCountry', 'birthState', 'deathYear', 'deathMonth', 'deathDay',
                         'deathCountry', 'deathState', 'deathCity', 'nameFirst', 'nameLast',
                         'nameGiven', 'weight', 'height', 'bats', 'throws', 'debut', 
                         'bbrefID', 'finalGame', 'retroID']]
people_data = people_data.fillna(value={'birthYear': 0, 'birthMonth': 0, 'birthDay': 0,
                                         'deathYear': 0, 'deathMonth': 0, 'deathDay': 0,
                                         'weight': 0, 'height': 0})
people_data.to_sql('people', conn, if_exists='append', index=False)

# Teams table
teams_data = teams_df.copy()
teams_data = teams_data.fillna(0)
# Convert string columns that should be integers when they're numeric
for col in ['Rank', 'G', 'Ghome', 'W', 'L', 'R', 'AB', 'H', '2B', '3B', 'HR', 'BB', 'SO',
            'SB', 'CS', 'HBP', 'SF', 'RA', 'ER', 'CG', 'SHO', 'SV', 'IPouts', 'HA', 'HRA',
            'BBA', 'SOA', 'E', 'DP', 'attendance', 'BPF', 'PPF']:
    if col in teams_data.columns:
        teams_data[col] = pd.to_numeric(teams_data[col], errors='coerce').fillna(0).astype(int)

teams_data.to_sql('teams', conn, if_exists='append', index=False)

# Batting table
batting_data = batting_df.copy()
batting_data = batting_data.fillna(0)
# Convert numeric columns
for col in ['yearID', 'stint', 'G', 'AB', 'R', 'H', '2B', '3B', 'HR', 'RBI', 'SB', 'CS',
            'BB', 'SO', 'IBB', 'HBP', 'SH', 'SF', 'GIDP']:
    if col in batting_data.columns:
        batting_data[col] = pd.to_numeric(batting_data[col], errors='coerce').fillna(0).astype(int)

# Rename columns with numbers to avoid SQL issues during insertion
batting_data = batting_data.rename(columns={'2B': '2B', '3B': '3B'})
batting_data.to_sql('batting', conn, if_exists='append', index=False)

conn.commit()
conn.close()

print("Database created successfully: baseball.db")
print("Tables created: people, teams, batting")
print("Primary keys and foreign keys configured as specified")
