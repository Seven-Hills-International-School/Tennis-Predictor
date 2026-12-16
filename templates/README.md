# Tennis website — index.html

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

## 2. What the file does

HTML describes the visible page, CSS styles it and Jinja uses values supplied by Python. The browser receives rendered HTML. Jinja has two important forms: double curly braces print a value; curly braces with percent signs control loops and conditions.

## 3. Template walkthrough

### Document structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Tennis Predictor</title>
<style>
```

**Line by line** (numbering within this snippet):

1. Declares modern HTML.
2. Opens the document and identifies the language.
3. Starts metadata and styles.
4. Chooses UTF-8 text encoding.
5. Sets the browser tab title.
6. Starts the CSS section.

### CSS rules

```css
body { font: 16px system-ui; background: #edf4ef; color: #173c2b; max-width: 860px; margin: 35px auto; padding: 16px; }
section, form { background: white; padding: 22px; margin: 16px 0; border-radius: 12px; }
select, button { font: inherit; padding: 10px; margin: 5px; max-width: 100%; }
button { background: #175f43; color: white; border: 0; border-radius: 6px; cursor: pointer; }
.bar { display: flex; overflow: hidden; border-radius: 6px; height: 28px; background: #e4e9e5; }
.a { background: #21865b; } .b { background: #6a75ae; }
img { width: 100%; } small { color: #52665a; }
```

**Line by line** (numbering within this snippet):

1. Styles page font, colours, centred maximum width and padding.
2. Gives sections and forms white backgrounds, spacing and rounded corners.
3. Styles selects and buttons; limits their width.
4. Styles the Predict button and changes the cursor on hover.
5. Makes the bar display adjacent children horizontally, clips overflow and sets the height.
6. Defines green and purple bar segment colours.
7. Makes images fill their container and sets small-print colour.

### Build the first dropdown

```html
</style>
</head>
<body>
<h1>Tennis match predictor</h1>
<p>Choose two players and a court surface.</p>
<form method="post">
<label>Player A <select name="a">
{% for player in players %}
<option {% if player == a %}selected{% endif %}>{{ player }}</option>
{% endfor %}
</select></label>
```

**Line by line** (numbering within this snippet):

1. Ends CSS.
2. Ends the head section.
3. Starts the visible page.
4. Displays the heading.
5. Displays a short instruction.
6. Starts a form submitted by POST.
7. Creates a select named a for the first player.
8. Loops over every player name sent by Python.
9. Creates one option per player. Jinja marks the selected player and prints its name.
10. Ends the loop.
11. Closes the select and label.

### Second dropdown and court

```html
<label>Player B <select name="b">
{% for player in players %}
<option {% if player == b %}selected{% endif %}>{{ player }}</option>
{% endfor %}
</select></label>
<label>Surface <select name="surface">
{% for court in ["Hard", "Clay", "Grass"] %}
<option {% if court == surface %}selected{% endif %}>{{ court }}</option>
{% endfor %}
</select></label>
<button>Predict</button>
<p>{{ error }}</p>
</form>
```

**Line by line** (numbering within this snippet):

1. Creates a select named b for player B.
2. Loops over the same list of players.
3. Creates an option and preserves the selected B.
4. Ends the loop.
5. Closes the second select and label.
6. Creates a select named surface.
7. Loops over the three available surface strings.
8. Creates each option and marks the chosen court.
9. Ends the loop.
10. Closes the court select.
11. Submits the form to Flask.
12. Prints the error sent by Python, if any.
13. Ends the form.

### Show the prediction

```html
{% if result %}
<section>
<h2>Predicted winner: {% if result[0] > result[1] %}{{ a }}{% elif result[1] > result[0] %}{{ b }}{% else %}Too close to call{% endif %}</h2>
<p>{{ a }}: {{ result[0] }}% &nbsp; | &nbsp; {{ b }}: {{ result[1] }}%</p>
<div class="bar"><div class="a" style="width: {{ result[0] }}%"></div><div class="b" style="width: {{ result[1] }}%"></div></div>
<p>Latest dataset ranks: {{ ranks[a]|int }} vs {{ ranks[b]|int }}</p>
```

**Line by line** (numbering within this snippet):

1. Only displays the prediction section if Python supplied a nonempty result.
2. Starts a section for results.
3. Compares the two rounded percentages and prints the larger player's name, or a tie message.
4. Displays names and percentages; &nbsp; is a nonbreaking space.
5. Creates two horizontal coloured segments whose widths are the estimated percentages.
6. Looks up each player's recorded rank; the Jinja int filter displays it as an integer.

### Historical surface results

```html
<h3>Historical results on {{ surface }}</h3>
{% for name, wins, losses in [(a, result[2], result[3]), (b, result[4], result[5])] %}
<p>{{ name }}: {{ wins }} wins / {{ losses }} losses</p>
{% if wins + losses > 0 %}
<div class="bar"><div class="a" style="width: {{ 100*wins/(wins+losses) }}%"></div><div class="b" style="width: {{ 100*losses/(wins+losses) }}%"></div></div>
{% endif %}
{% endfor %}
```

**Line by line** (numbering within this snippet):

1. Displays the selected court name.
2. Creates two triples (name, wins, losses) and loops over them, assigning three variables each time.
3. Prints the historical counts for the current player.
4. Checks whether the player has any matches on this surface, avoiding division by zero.
5. Calculates the win and loss percentages to set the bar widths.
6. Ends the condition.
7. Ends the player loop.

### Head-to-head results

```html
<h3>Head-to-head (all surfaces)</h3>
<p>{{ a }} {{ result[6] }} — {{ result[7] }} {{ b }}</p>
{% if result[6] + result[7] > 0 %}
<div class="bar"><div class="a" style="width: {{ 100*result[6]/(result[6]+result[7]) }}%"></div><div class="b" style="width: {{ 100*result[7]/(result[6]+result[7]) }}%"></div></div>
{% endif %}
<small>Historical records and model estimates, not guaranteed outcomes. Green = A (or wins); purple = B (or losses).</small>
</section>
{% endif %}
```

**Line by line** (numbering within this snippet):

1. Displays the heading.
2. Displays the count of A's wins and B's wins against each other.
3. Checks that at least one meeting is recorded.
4. Draws bars proportional to their head-to-head wins.
5. Ends the condition.
6. Explains the colours and the uncertainty of the forecast.
7. Closes the results section.
8. Ends the original if result condition.

### Show the generated plots

```html
<section><h2>How the model works</h2><img src="/chart/feature_importance.png" alt="Feature importance"><img src="/chart/decision_tree.png" alt="Decision tree"></section>
</body></html>
```

**Line by line** (numbering within this snippet):

1. Adds a section and two image elements. The src URLs call the chart route in app.py; alt text describes the images.
2. Closes the body and HTML document.

## 4. Experiments

Change the CSS colours, heading or bar height, then refresh. Try replacing the percentage bar with a different visual style. The chart PNGs come from Matplotlib in train.py, while the horizontal bars are made with CSS widths. Changes to HTML presentation do not retrain the model. See [the Python guide](../README-app.md) to trace every supplied variable.
