# Ranking predictor — sorted_rank.py

## 1. How to run (start here)

1. Press Windows + R, type `cmd`, press Enter.
2. Enter the folder that contains the Python files and matches.csv (replace the path if you copied the project elsewhere).

```bat
cd /d "C:\Users\Dragos\Desktop\code\predictor\tennis"
python --version
```

The workstation uses **Python 3.14.0 (64-bit)**. If Python is missing, install it and enable Add Python to PATH. If multiple Python versions are installed, use `py -3.14` instead of `python`.

3. Install the tested library versions if missing:

```bat
python -m pip install numpy==2.5.5 pandas==3.0.2
```

If you encounter conflicting packages, create a project environment using `python -m venv .venv`, activate it using `.venv\Scripts\activate.bat`, then repeat the install command. NumPy 2.5.5 conflicts with some older OpenCV versions; OpenCV is not needed here.

4. Run:

```bat
python sorted_rank.py
```

Enter the exact full player names (for example `Carlos Alcaraz` and `Jannik Sinner`). A smaller rank number means a better position.

Use Ctrl+C to stop the server. Run files with `python filename.py` (not `python -m filename.py`).

## 2. What the code does

It first demonstrates sorting winners by rank, then combines winner and loser records to find one latest rank per player. Finally, it compares players' positions in the sorted list.

## 3. Code walkthrough

### Read and sort

```python
import pandas as pd

matches = pd.read_csv("matches.csv")

rankings = matches[["winner_name", "winner_rank"]]

rankings = rankings.sort_values("winner_rank")

print(rankings)
```

**Line by line** (numbering within this snippet):

1. Imports Pandas.
2. Blank separator.
3. Loads the matches table.
4. Blank separator.
5. Selects two columns (double brackets select a DataFrame).
6. Blank separator.
7. Sorts by rank ascending by default. Names may be repeated.
8. Blank separator.
9. Displays this initial table.

### Combine both sides

```python
winners = matches[["winner_name", "winner_rank", "tourney_date"]]
winners.columns = ["name", "rank", "date"]

losers = matches[["loser_name", "loser_rank", "tourney_date"]]
losers.columns = ["name", "rank", "date"]

rankings = pd.concat([winners, losers])
```

**Line by line** (numbering within this snippet):

1. Selects the relevant winner columns.
2. Renames them to a common schema.
3. Blank separator.
4. Selects corresponding loser columns.
5. Renames them to the same schema.
6. Blank separator.
7. Stacks both sets of rows into one DataFrame.

### Keep the latest ranking

```python
rankings = rankings.dropna()
rankings = rankings.sort_values("date", ascending=False)
rankings = rankings.drop_duplicates("name")
rankings = rankings.sort_values("rank")

print(rankings)

players = rankings["name"].tolist()
```

**Line by line** (numbering within this snippet):

1. Removes rows with missing values.
2. Places newest tournament dates first.
3. Keeps the first row for each name (latest available date).
4. Orders unique players by ascending rank.
5. Blank separator.
6. Displays the sorted table.
7. Blank separator.
8. Converts the name column into an ordinary Python list.

### Compare list positions

```python
player1 = input("First player: ")
player2 = input("Second player: ")

if player1 not in players or player2 not in players:
    print("Player not found!")
elif players.index(player1) < players.index(player2):
    print("Predicted winner:", player1)
elif players.index(player1) > players.index(player2):
    print("Predicted winner:", player2)
else:
    print("Draw!")
```

**Line by line** (numbering within this snippet):

1. Reads the first name.
2. Reads the second name.
3. Blank separator.
4. Checks if either name is absent from the list before calling index.
5. Prints an error.
6. Checks if player 1 is earlier in the sorted list.
7. Predicts player 1.
8. Otherwise checks if player 2 is earlier.
9. Predicts player 2.
10. Otherwise the list indices are identical (same player).
11. Prints Draw; this is not an actual tennis match result.

## 4. Experiment and limitation

For players = ["A", "B", "C"], players.index("B") returns 1. Ranking positions may differ from actual ATP rank numbers. The list also imposes an arbitrary order on tied ranking numbers; a more careful predictor can compare the actual rank values and report a tie. These ranks are historical, not current live rankings.
