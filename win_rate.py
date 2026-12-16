import pandas as pd

matches = pd.read_csv("matches.csv")

print(matches["loser_name"])
print(matches["loser_name"].value_counts())
print(matches["loser_name"].value_counts().idxmax())
losses = matches["loser_name"].value_counts()

print(losses.idxmax(), losses.max())


def win_rate(player):
    wins = len(matches[matches["winner_name"] == player])
    losses = len(matches[matches["loser_name"] == player])

    if wins + losses == 0:
        return 0.5

    return wins / (wins + losses)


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
