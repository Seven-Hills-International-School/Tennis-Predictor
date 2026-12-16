# Tennis website — app.py

## 1. How to run (start here)

Press Windows + R, type `cmd`, press Enter. Run these commands from the parent tennis folder, NOT from the templates folder. Replace the path if you have copied the project elsewhere.

```bat
cd /d "C:\Users\Dragos\Desktop\code\predictor\tennis"
python --version
python -m pip install numpy==2.5.5 pandas==3.0.2 scikit-learn==1.8.0 matplotlib==3.10.8 joblib==1.5.3 Flask==3.1.3
python train.py
python app.py
```

The workstation uses Python **3.14.0 (64-bit)**. Install Python with Add Python to PATH if the command is missing. If necessary use `py -3.14` instead of `python`. If dependencies conflict with other projects, first create a virtual environment using `python -m venv .venv` and activate it with `.venv\Scripts\activate.bat`. NumPy 2.5.5 may conflict with older OpenCV; this project does not use OpenCV.

If model.joblib and the two PNG files already exist, skip training. Keep the terminal open and visit http://127.0.0.1:5000. Choose two different players and a surface, then click Predict. Ctrl+C stops the server. Do not open index.html directly; Flask must render its template instructions.

## 2. Responsibilities

The Python program starts a Flask server, loads the saved model, obtains the most recent recorded ranks, accepts browser input, predicts the outcome and counts historical results. It passes those values to index.html. It does not retrain the model when a user clicks Predict.

## 3. Code walkthrough

### Start the application

```python
import pandas as pd
import joblib
from flask import Flask, render_template, request, send_from_directory

app = Flask(__name__)
model = joblib.load("model.joblib")
matches = pd.read_csv("matches.csv")
```

**Line by line** (numbering within this snippet):

1. Imports Pandas for table operations.
2. Imports the library used to save and load the trained model.
3. Imports Flask, the template renderer, incoming request information and a file-serving helper.
4. Blank separator.
5. Creates the local web application; __name__ helps Flask locate templates.
6. Loads the trained tree. Only load trusted joblib files.
7. Loads the historical matches into a DataFrame.

### Find players and historical rankings

```python
winners = matches[["winner_name", "winner_rank", "tourney_date"]]
winners.columns = ["name", "rank", "date"]
losers = matches[["loser_name", "loser_rank", "tourney_date"]]
losers.columns = ["name", "rank", "date"]

rankings = pd.concat([winners, losers]).dropna()
rankings = rankings.sort_values("date").drop_duplicates("name", keep="last")
ranks = rankings.set_index("name")["rank"].to_dict()
players = sorted(ranks)
```

**Line by line** (numbering within this snippet):

1. Selects player name, rank and date from each winner record.
2. Renames the three columns to common names.
3. Selects the corresponding loser columns.
4. Renames them to match the winner table.
5. Blank separator.
6. Stacks the tables vertically and removes missing rows.
7. Sorts by oldest to newest, then keeps only the last row for each name.
8. Uses the name as index, selects rank and converts the series into a dictionary.
9. Creates a list of the dictionary's keys (player names) in alphabetical order.

### Define the page

```python
@app.route("/", methods=["GET", "POST"])
def home():
    a = players[0]
    b = players[1]
    surface = "Hard"
    result = None
    error = ""
```

**Line by line** (numbering within this snippet):

1. Registers the home page and permits both GET (visit) and POST (submit).
2. Defines the function called when a request arrives.
3. Selects the first alphabetical name by default.
4. Selects the second name by default.
5. Sets Hard as the default court.
6. Uses None to indicate that no prediction has been made.
7. Starts with an empty error string.

### Read and validate the form

```python
    if request.method == "POST":
        a = request.form["a"]
        b = request.form["b"]
        surface = request.form["surface"]

        if a == b or a not in ranks or b not in ranks:
            error = "Choose two different players."
        else:
```

**Line by line** (numbering within this snippet):

1. Only performs the prediction for a submitted form.
2. Reads the first select field named a.
3. Reads the second select field named b.
4. Reads the court select field.
5. Blank separator.
6. Rejects identical players or missing dictionary keys.
7. Sets an error message for HTML to display.
8. Otherwise the input is valid enough for the prediction block.

### Predict with the trained model

```python
            X = [[ranks[b] - ranks[a], int(surface == "Hard"),
                  int(surface == "Clay"), int(surface == "Grass")]]
            p = model.predict_proba(X)[0][1]
            # Make the forecast independent of the order of the two names.
            X[0][0] = -X[0][0]
            p = (p + 1 - model.predict_proba(X)[0][1]) / 2
```

**Line by line** (numbering within this snippet):

1. Creates a two-dimensional list containing one example. Rank advantage is B's rank minus A's; int converts a surface comparison into 0 or 1.
2. Completes the feature row with Clay and Grass flags, in the same order used during training.
3. predict_proba gives a probability for each class. [0] selects our one row; [1] selects class 1 (A wins).
4. Explains why the next two lines reverse the feature.
5. Negates the ranking difference, which swaps the two players conceptually. The court stays unchanged.
6. Computes the mean of the original A-win estimate and the complement of the reversed B-win estimate. This makes the forecast symmetric when the player names are swapped.

If the original estimate is 0.70 and the reversed estimate is 0.40, the final estimate for A is (0.70 + 1 - 0.40)/2 = 0.65. The model's probabilities are uncalibrated estimates, not guaranteed chances of winning.

### Calculate historical statistics

```python
            games = matches[matches["surface"] == surface]
            a_wins = sum(games["winner_name"] == a)
            a_losses = sum(games["loser_name"] == a)
            b_wins = sum(games["winner_name"] == b)
            b_losses = sum(games["loser_name"] == b)
            h2h_a = sum((matches["winner_name"] == a) & (matches["loser_name"] == b))
            h2h_b = sum((matches["winner_name"] == b) & (matches["loser_name"] == a))
```

**Line by line** (numbering within this snippet):

1. Filters matches to the selected surface.
2. Counts True values where A is the winner.
3. Counts True values where A is the loser.
4. Counts wins for B.
5. Counts losses for B.
6. Counts matches where A beat B; & combines the two Pandas conditions element by element.
7. Counts matches where B beat A. These last two counts use all surfaces.

### Send results to HTML

```python
            result = [round(p * 100, 1), round((1-p) * 100, 1),
                      a_wins, a_losses, b_wins, b_losses, h2h_a, h2h_b]

    return render_template("index.html", players=players, ranks=ranks,
                           a=a, b=b, surface=surface, result=result, error=error)
```

**Line by line** (numbering within this snippet):

1. Starts a list with A and B probabilities as percentages rounded to one decimal place.
2. Adds six historical counts in a fixed order.
3. Blank separator.
4. Renders index.html, passing the names and rank dictionary.
5. Also passes the selected names, surface, result list and error string.

The result list has eight positions:

| Index | Value |
| --- | --- |
| 0 | A estimated win percentage |
| 1 | B estimated win percentage |
| 2 | A wins on selected surface |
| 3 | A losses on selected surface |
| 4 | B wins on selected surface |
| 5 | B losses on selected surface |
| 6 | A wins against B (all surfaces) |
| 7 | B wins against A (all surfaces) |

### Serve the charts and run the server

```python
@app.route("/chart/<name>")
def chart(name):
    if name not in ["decision_tree.png", "feature_importance.png"]:
        return "", 404
    return send_from_directory(".", name)

app.run()
```

**Line by line** (numbering within this snippet):

1. Registers a URL containing a variable filename.
2. Defines a function that receives that filename.
3. Allows only the two expected generated charts.
4. Returns an empty response with HTTP 404 if the file is not permitted.
5. Serves the requested PNG from the project directory.
6. Blank separator.
7. Starts the local Flask development server on its default port 5000.

## 4. Follow a request

Browser form -> POST -> home() -> model.predict_proba() -> historical statistics -> render_template() -> HTML response. The chart images are fetched through a separate GET request. See [the HTML guide](templates/README.md) to understand the visual part.

## 5. Experiments and limitations

Try reversing the two players: the percentages should swap, apart from rounding. Try another surface and inspect the decision tree to see whether it uses that feature. Compare the number of matches with the historical win fraction. The historical charts do not enter the model. Ranks come from the CSV, not live ATP data. The local Flask server is a teaching demo, not a production deployment.
