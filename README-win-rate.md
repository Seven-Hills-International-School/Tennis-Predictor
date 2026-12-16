# Win-rate predictor — win_rate.py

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
python win_rate.py
```

The first prints show dataset exploration. Enter exact full names, including capital letters: `Carlos Alcaraz` and `Jannik Sinner`. A missing name returns 0.5 in this existing example.

Use Ctrl+C to stop the server. Run files with `python filename.py` (not `python -m filename.py`).

## 2. What the code does

It loads matches, explores loss counts, calculates a win fraction for each player, then compares them. This is a statistical heuristic, not machine learning.

## 3. Code walkthrough

### Explore the CSV

```python
import pandas as pd

matches = pd.read_csv("matches.csv")

print(matches["loser_name"])
print(matches["loser_name"].value_counts())
print(matches["loser_name"].value_counts().idxmax())
losses = matches["loser_name"].value_counts()

print(losses.idxmax(), losses.max())
```

**Line by line** (numbering within this snippet):

1. Imports Pandas and gives it the short name pd.
2. Blank separator.
3. Reads the CSV into a DataFrame called matches.
4. Blank separator.
5. Prints the loser_name column.
6. Counts occurrences of each loser, sorted most frequent first.
7. Returns the name with the greatest number of losses.
8. Stores those counts in the variable losses.
9. Blank separator.
10. Prints the player with the maximum count and that count. This does not necessarily mean they are the worst player.

### Calculate the win rate

```python
def win_rate(player):
    wins = len(matches[matches["winner_name"] == player])
    losses = len(matches[matches["loser_name"] == player])

    if wins + losses == 0:
        return 0.5

    return wins / (wins + losses)
```

**Line by line** (numbering within this snippet):

1. Defines a function which receives a player name.
2. Selects rows in which this name appears in winner_name and counts them.
3. Selects and counts rows in which the name appears in loser_name.
4. Blank separator.
5. Tests whether no matches were found; division by zero would be invalid.
6. Returns 0.5 as a fallback. It does NOT prove the player wins 50% of matches.
7. Blank separator.
8. Divides the number of wins by all matches played.

### Read names and compare

```python
player1 = input("First player: ")
player2 = input("Second player: ")

rate1 = win_rate(player1)
rate2 = win_rate(player2)

print(player1, "Win rate:", rate1)
print(player2, "Win rate:", rate2)

if rate1 > rate2:
    print("Predicted winner:", player1)
elif rate2 > rate1:
    print("Predicted winner:", player2)
else:
    print("Too close to predict!")
```

**Line by line** (numbering within this snippet):

1. Reads the first name.
2. Reads the second name.
3. Blank separator.
4. Calls the function for player 1.
5. Calls the function for player 2.
6. Blank separator.
7. Displays player 1's win fraction.
8. Displays player 2's win fraction.
9. Blank separator.
10. Tests whether the first player has the greater rate.
11. Prints player 1 if so.
12. Otherwise checks if the second rate is greater.
13. Prints player 2 if so.
14. Otherwise the rates match.
15. Reports that this heuristic cannot distinguish them.

## 4. Example and experiment

If a player has 8 wins and 2 losses, their rate is 8/10 = 0.8. Another player with 6 wins and 4 losses has 0.6. The heuristic selects the first.

Try printing win rates as percentages using `round(rate1 * 100, 2)`. Then try an unknown name; the fallback demonstrates why input validation matters.
