# Machine learning — train.py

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
python -m pip install numpy==2.5.5 pandas==3.0.2 scikit-learn==1.8.0 matplotlib==3.10.8 joblib==1.5.3
```

If you encounter conflicting packages, create a project environment using `python -m venv .venv`, activate it using `.venv\Scripts\activate.bat`, then repeat the install command. NumPy 2.5.5 conflicts with some older OpenCV versions; OpenCV is not needed here.

4. Run:

```bat
python train.py
```

The script prints the training and test counts and accuracy, then saves model.joblib, decision_tree.png and feature_importance.png. Open the PNGs from File Explorer. Re-running overwrites these generated files.

Use Ctrl+C to stop the server. Run files with `python filename.py` (not `python -m filename.py`).

## 2. Responsibilities and vocabulary

The script reads data, creates labelled examples, divides older and newer tournament dates, trains a small decision tree, tests it, saves it and generates two plots.

- Feature: an input number used to predict.
- Label: the correct answer (1 means player A won, 0 means B won).
- Model: a decision tree with learned questions such as rank advantage > a threshold.
- Entropy: a measure of how mixed the labels are. The tree chooses splits that reduce uncertainty.
- Accuracy: correct predictions divided by all predictions on the test data.

## 3. Code walkthrough

### Import libraries and prepare the data

```python
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, plot_tree
import joblib

matches = pd.read_csv("matches.csv")
matches = matches.dropna(subset=["winner_rank", "loser_rank", "surface"])
matches = matches.sort_values("tourney_date")
```

**Line by line** (numbering within this snippet):

1. Imports Pandas for table operations.
2. Imports plotting functions as plt.
3. Imports the classifier and the tree-drawing function from scikit-learn.
4. Imports joblib for model persistence.
5. Blank separator.
6. Loads the original dataset.
7. Removes rows without either ranking or a recorded surface.
8. Sorts rows by tournament date.

### Create labelled examples

```python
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
```

**Line by line** (numbering within this snippet):

1. Defines a function that converts a table of matches into examples.
2. Starts an empty list for feature rows.
3. Starts an empty list for labels.
4. Blank separator.
5. Iterates over each row. iterrows returns an index and a row; underscore means the index is unused.
6. Computes B's rank minus A's rank when A is the winner. Positive means A has a better rank.
7. Converts True to 1 and False to 0 for Hard.
8. Does the same for Clay.
9. Does the same for Grass; other surfaces have all three flags zero.
10. Blank separator.
11. Adds the example in which A is the original winner.
12. Adds the matching label 1.
13. Adds the reversed example, negating the rank advantage but keeping the same surface.
14. Adds the matching label 0 (B wins).
15. Blank separator.
16. Returns both lists so the training code can use them.

For a Hard match won by rank 4 against rank 10, the two feature rows are [6, 1, 0, 0] and [-6, 1, 0, 0], with labels 1 and 0. The model never sees the final score, match duration or winner name as an input. Both orientations of one original match are kept together in the same split.

### Split by time

```python
dates = matches["tourney_date"].unique()
cutoff = dates[int(len(dates) * 0.8)]
X_train, y_train = examples(matches[matches["tourney_date"] < cutoff])
X_test, y_test = examples(matches[matches["tourney_date"] >= cutoff])
```

**Line by line** (numbering within this snippet):

1. Collects distinct tournament dates in sorted order.
2. Chooses the date at approximately 80% of the distinct dates (not 80% of all matches).
3. Uses only earlier dates to build training examples and unpacks the two returned lists.
4. Uses the cutoff and later dates for test examples. No match appears in both sets.

### Train and measure accuracy

```python
model = DecisionTreeClassifier(criterion="entropy", max_depth=3, random_state=1)
model.fit(X_train, y_train)

print("Training examples:", len(X_train))
print("Test examples:", len(X_test))
print("Test accuracy:", round(model.score(X_test, y_test) * 100, 2), "%")
```

**Line by line** (numbering within this snippet):

1. Creates a tree using entropy to choose splits, a depth limit of three to keep the tree understandable, and a fixed random seed for reproducibility.
2. Learns split thresholds from the training rows and labels.
3. Blank separator.
4. Prints the number of training rows, not original matches.
5. Prints the number of test rows.
6. Computes classification accuracy on the test data, converts to percent and rounds to two decimal places.

### Save the model

```python
joblib.dump(model, "model.joblib")
```

**Line by line** (numbering within this snippet):

1. Serialises the fitted tree, including its learned split rules and leaf statistics. This is not a neural-network weight file. Load only a trusted joblib file.

### Plot the learned questions

```python
features = ["Rank advantage", "Hard", "Clay", "Grass"]
plt.figure(figsize=(14, 7))
plot_tree(model, feature_names=features, class_names=["B wins", "A wins"],
          filled=True, rounded=True, fontsize=9)
plt.tight_layout()
plt.savefig("decision_tree.png")
plt.close()
```

**Line by line** (numbering within this snippet):

1. Names the four input features in their exact order.
2. Creates a large plotting figure in inches.
3. Draws the trained decision tree, identifying input features and output classes.
4. Uses coloured nodes, rounded borders and font size nine.
5. Adjusts the figure layout to fit the labels.
6. Writes the figure to a PNG file.
7. Closes the figure to free resources.

### Plot feature importance

```python
plt.bar(features, model.feature_importances_)
plt.title("Which features did the tree use?")
plt.ylabel("Feature importance")
plt.tight_layout()
plt.savefig("feature_importance.png")
plt.close()
```

**Line by line** (numbering within this snippet):

1. Draws a bar for each feature showing its importance within this particular tree.
2. Sets the chart title.
3. Labels the vertical axis.
4. Adjusts the layout.
5. Saves the second PNG.
6. Closes the figure.

## 4. Test result and experiments

The verified run produced 5,630 training rows, 430 test rows and 62.09% accuracy. This is the score for the raw classifier; the web interface averages the two orientation probabilities and has not separately been scored. The test data is a small late-2024 sample and not a guarantee of future performance. Tree importance measures split contributions, not causation.

Try max_depth=1, 2, 3 and 5, inspect the tree and compare results. Try criterion="gini". For a final fair evaluation, do not repeatedly choose hyperparameters using the same final test set; keep separate validation data or hold out another period. Compare the rank-only baseline on the same test matches.
