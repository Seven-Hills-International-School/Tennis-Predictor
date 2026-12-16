import pandas as pd
import joblib
from flask import Flask, render_template, request, send_from_directory

app = Flask(__name__)
model = joblib.load("model.joblib")
matches = pd.read_csv("matches.csv")

# Find the latest recorded rank for every player.
winners = matches[["winner_name", "winner_rank", "tourney_date"]]
winners.columns = ["name", "rank", "date"]
losers = matches[["loser_name", "loser_rank", "tourney_date"]]
losers.columns = ["name", "rank", "date"]

rankings = pd.concat([winners, losers]).dropna()
rankings = rankings.sort_values("date").drop_duplicates("name", keep="last")
ranks = rankings.set_index("name")["rank"].to_dict()
players = sorted(ranks)

@app.route("/", methods=["GET", "POST"])
def home():
    a = players[0]
    b = players[1]
    surface = "Hard"
    result = None
    error = ""

    if request.method == "POST":
        a = request.form["a"]
        b = request.form["b"]
        surface = request.form["surface"]

        if a == b or a not in ranks or b not in ranks:
            error = "Choose two different players."
        else:
            X = [[ranks[b] - ranks[a], int(surface == "Hard"),
                  int(surface == "Clay"), int(surface == "Grass")]]
            p = model.predict_proba(X)[0][1]
            # Make the forecast independent of the order of the two names.
            X[0][0] = -X[0][0]
            p = (p + 1 - model.predict_proba(X)[0][1]) / 2

            games = matches[matches["surface"] == surface]
            a_wins = sum(games["winner_name"] == a)
            a_losses = sum(games["loser_name"] == a)
            b_wins = sum(games["winner_name"] == b)
            b_losses = sum(games["loser_name"] == b)
            h2h_a = sum((matches["winner_name"] == a) & (matches["loser_name"] == b))
            h2h_b = sum((matches["winner_name"] == b) & (matches["loser_name"] == a))

            result = [round(p * 100, 1), round((1-p) * 100, 1),
                      a_wins, a_losses, b_wins, b_losses, h2h_a, h2h_b]

    return render_template("index.html", players=players, ranks=ranks,
                           a=a, b=b, surface=surface, result=result, error=error)

@app.route("/chart/<name>")
def chart(name):
    if name not in ["decision_tree.png", "feature_importance.png"]:
        return "", 404
    return send_from_directory(".", name)

app.run()
