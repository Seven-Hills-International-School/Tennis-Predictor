import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, plot_tree
import joblib

matches = pd.read_csv("matches.csv")
matches = matches.dropna(subset=["winner_rank", "loser_rank", "surface"])
matches = matches.sort_values("tourney_date")

# Build two examples from each match: A wins, B wins.
def examples(games):
    X = []
    y = []

    for _, game in games.iterrows():
        difference = game["loser_rank"] - game["winner_rank"]
        hard = int(game["surface"] == "Hard")
        clay = int(game["surface"] == "Clay")
        grass = int(game["surface"] == "Grass")

        X.append([difference, hard, clay, grass])
        y.append(1)
        X.append([-difference, hard, clay, grass])
        y.append(0)

    return X, y

# Train on older tournaments and test on newer ones.
dates = matches["tourney_date"].unique()
cutoff = dates[int(len(dates) * 0.8)]
X_train, y_train = examples(matches[matches["tourney_date"] < cutoff])
X_test, y_test = examples(matches[matches["tourney_date"] >= cutoff])

model = DecisionTreeClassifier(criterion="entropy", max_depth=3, random_state=1)
model.fit(X_train, y_train)

print("Training examples:", len(X_train))
print("Test examples:", len(X_test))
print("Test accuracy:", round(model.score(X_test, y_test) * 100, 2), "%")

# Save the trained tree, including its learned split rules.
joblib.dump(model, "model.joblib")

features = ["Rank advantage", "Hard", "Clay", "Grass"]
plt.figure(figsize=(14, 7))
plot_tree(model, feature_names=features, class_names=["B wins", "A wins"],
          filled=True, rounded=True, fontsize=9)
plt.tight_layout()
plt.savefig("decision_tree.png")
plt.close()

plt.bar(features, model.feature_importances_)
plt.title("Which features did the tree use?")
plt.ylabel("Feature importance")
plt.tight_layout()
plt.savefig("feature_importance.png")
plt.close()
