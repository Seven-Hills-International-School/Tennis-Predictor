import pandas as pd

matches = pd.read_csv("matches.csv")

rankings = matches[["winner_name", "winner_rank"]]

rankings = rankings.sort_values("winner_rank")

print(rankings)

winners = matches[["winner_name", "winner_rank", "tourney_date"]]
winners.columns = ["name", "rank", "date"]

losers = matches[["loser_name", "loser_rank", "tourney_date"]]
losers.columns = ["name", "rank", "date"]

rankings = pd.concat([winners, losers])

rankings = rankings.dropna()
rankings = rankings.sort_values("date", ascending=False)
rankings = rankings.drop_duplicates("name")
rankings = rankings.sort_values("rank")

print(rankings)

players = rankings["name"].tolist()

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
