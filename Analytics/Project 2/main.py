"""
 IGN Dataset (ign.csv)
Pandas + NumPy + Matplotlib - Scenarios 1 to 5
"""

import os                              # for creating the graphs folder
import numpy as np                     # numerical operations (np.diff, np.select ...)
import pandas as pd                    # data loading / cleaning / grouping
import matplotlib.pyplot as plt        # plotting

# Folder where all graphs are saved (push this folder to GitHub)
GRAPHS_DIR = "graphs"
# exist_ok=True -> do not raise an error if the folder already exists
os.makedirs(GRAPHS_DIR, exist_ok=True)


def save(filename):
    # os.path.join builds the path "graphs/<filename>" in a way that works on any OS
    # bbox_inches="tight" -> trims extra white space so labels are not cut off in the image
    plt.savefig(os.path.join(GRAPHS_DIR, filename), bbox_inches="tight")


# =====================================================================
# Scenario 1: Data Loading & Preprocessing
# ---------------------------------------------------------------------
'''
 You are given the ign.csv dataset containing game reviews.
 Tasks:
   1. Load the dataset using Pandas.
   2. Display:
        - First 5 rows (head())
        - Last 5 rows (tail())
        - Shape of dataset
   3. Remove the unnecessary column: "Unnamed: 0" (index column)
   4. Check for missing values in: score, genre, platform
   5. Handle missing values:
       - Fill numeric column score with mean
        - Fill categorical column genre with mode
   6. Ensure correct data types:
        - score -> float
        - release_year, release_month, release_day -> integer
'''
# =====================================================================

print("=" * 60)          # "=" * 60 repeats the character 60 times (a divider line)
print("SCENARIO 1: Data Loading & Preprocessing")
print("=" * 60)

# 1. Load dataset
df = pd.read_csv("ign.csv")

# 2. Display head, tail, shape
print("\nFirst 5 rows:\n", df.head())
print("\nLast 5 rows:\n", df.tail())
print("\nShape of dataset:", df.shape)     # shape = (number of rows, number of columns)

# 3. Remove the unnecessary index column
# Check first so the code does not crash if the column is already missing
if "Unnamed: 0" in df.columns:
    df = df.drop(columns=["Unnamed: 0"])   # drop() returns a new DataFrame, so we reassign it

# 4. Check missing values
# isnull() -> True/False for each cell, sum() -> counts the True values per column
print("\nMissing values:\n", df[["score", "genre", "platform"]].isnull().sum())

# 5. Handle missing values
# errors="coerce" -> any value that cannot be converted to a number becomes NaN
# (instead of raising an error), so it can then be filled with the mean
df["score"] = pd.to_numeric(df["score"], errors="coerce")
df["score"] = df["score"].fillna(df["score"].mean())    # mean() ignores NaN automatically
# mode() returns a Series of the most frequent values (there can be ties),
# so [0] picks the first one -> a single value we can use for filling
df["genre"] = df["genre"].fillna(df["genre"].mode()[0])

# 6. Correct data types
df["score"] = df["score"].astype(float)
for col in ["release_year", "release_month", "release_day"]:
    # fillna(0) is needed because int cannot store NaN; astype(int) then converts safely
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

print("\nData types after cleaning:\n", df.dtypes)

# =====================================================================
# Scenario 2: Line Graph (Score Trend) + Save
# ---------------------------------------------------------------------
'''
  You want to analyze how game scores change over time.
 Tasks:
   1. Group data by release_year.
   2. Calculate average score per year using Pandas.
   3. Convert results into NumPy arrays.
   4. Plot a line graph:
        - X-axis -> release_year
        - Y-axis -> average score
   5. Add:
        - Title: "Average Game Score Over Years"
        - Axis labels
   6. Save the graph: plt.savefig("avg_score_trend.png")
'''
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 2: Average Game Score Over Years")
print("=" * 60)

# 1 & 2. Group rows by year, then take the mean of "score" inside each group
# Result is a Series: index = release_year, values = average score
yearly_avg = df.groupby("release_year")["score"].mean()

# 3. Convert to NumPy arrays (index -> years, values -> average scores)
years = yearly_avg.index.to_numpy()
avg_scores = yearly_avg.to_numpy()

# 4 & 5. Line graph
plt.figure(figsize=(10, 5))                         # figure size in inches (width, height)
plt.plot(years, avg_scores, marker="o", color="royalblue")   # marker="o" shows a dot per year
plt.title("Average Game Score Over Years")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)                           # alpha = transparency of the grid lines

# 6. Save (must be called BEFORE plt.show(), otherwise the saved image can be blank)
save("avg_score_trend.png")
plt.show()


# =====================================================================
# Scenario 3: Filtering + Bar Chart + Save
# ---------------------------------------------------------------------
'''
 You want to compare top platforms.
 Tasks:
   1. Filter dataset where: score > 7
   2. Count number of high-rated games per platform.
   3. Select top 10 platforms using Pandas.
   4. Convert data into NumPy arrays.
   5. Plot a bar chart:
        - X-axis -> platform
        - Y-axis -> count of games
   6. Rotate x-axis labels for readability.
  Save the graph: plt.savefig("top_platforms_bar.png")
  '''
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 3: Top Platforms with High-Rated Games (score > 7)")
print("=" * 60)

# 1. Boolean filtering: df["score"] > 7 gives True/False per row,
# and df[...] keeps only the rows where it is True
high_rated = df[df["score"] > 7]

# 2 & 3. value_counts() counts rows per platform and sorts from highest to lowest,
# so head(10) gives the top 10 platforms
top_platforms = high_rated["platform"].value_counts().head(10)
print(top_platforms)

# 4. Convert to NumPy arrays (index = platform names, values = counts)
platform_names = top_platforms.index.to_numpy()
platform_counts = top_platforms.to_numpy()

# 5 & 6. Bar chart with rotated labels
plt.figure(figsize=(10, 6))
plt.bar(platform_names, platform_counts, color="seagreen")
plt.title("Top 10 Platforms by Number of High-Rated Games (score > 7)")
plt.xlabel("Platform")
plt.ylabel("Count of Games")
# rotation=45 tilts the labels; ha="right" aligns their ends under the bars
plt.xticks(rotation=45, ha="right")

save("top_platforms_bar.png")
plt.show()


# =====================================================================
# Scenario 4: Aggregation + Pie Chart + Save
# ---------------------------------------------------------------------
'''
 You want to analyze genre distribution.
 Tasks:
   1. Count the number of games per genre.
   2. Select top 5 genres using Pandas.
   3. Prepare labels and values.
   4. Plot a pie chart:
        - Labels -> genre
        - Values -> count
   5. Add percentage labels (autopct).
   Save the graph: plt.savefig("genre_distribution.png")
'''
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 4: Genre Distribution (Top 5)")
print("=" * 60)

# 1 & 2. Count games per genre (sorted high -> low) and keep the top 5
top_genres = df["genre"].value_counts().head(5)
print(top_genres)

# 3. Labels (genre names) and values (counts) for the pie chart
labels = top_genres.index.to_numpy()
values = top_genres.to_numpy()

# 4 & 5. Pie chart with percentages
# autopct="%1.1f%%" -> show each slice's share with 1 decimal place and a % sign
#   (the double %% is needed to print a literal % character)
# startangle=140 -> rotates where the first slice starts, just for a nicer layout
plt.figure(figsize=(8, 8))
plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=140)
plt.title("Top 5 Genre Distribution")

save("genre_distribution.png")
plt.show()


# =====================================================================
# Scenario 5: Advanced Analysis + Multiple Graphs
# ---------------------------------------------------------------------
'''
 You are asked to perform a detailed analysis of review patterns.

 Part 1: Feature Engineering
   1. Create a new column score_category:
        - score >= 9      -> "Excellent"
        - 7 <= score < 9  -> "Good"
        - score < 7       -> "Average"
   2. Convert editors_choice: Y -> 1, N -> 0

 Part 2: NumPy Analysis
   3. Use NumPy to calculate yearly score growth using np.diff()
      on average yearly scores.

 Part 3: Visualizations
   Line Graph:
   4. Plot trend of average score per release_year.
   Stacked Bar Chart:
   5. Show count of score_category per release_year.
   Histogram:
   6. Plot distribution of score.

 Part 4: Save All Graphs
   plt.savefig("score_trend.png")
   plt.savefig("score_category_stacked.png")
   plt.savefig("score_distribution.png")

 Part 5: Insights - Identify:
   - Which years had highest scores
   - Whether high scores increased over time
   - If editors_choice correlates with high scores
'''
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 5: Advanced Analysis")
print("=" * 60)

# ---------- Part 1: Feature Engineering ----------

# 1. score_category
# np.select(conditions, choices, default):
#   checks the conditions in order for every row and picks the matching choice;
#   rows that match no condition get the default value ("Average" = score < 7)
df["score_category"] = np.select(
    [df["score"] >= 9, (df["score"] >= 7) & (df["score"] < 9)],   # & = AND (needs brackets)
    ["Excellent", "Good"],
    default="Average",
)

# 2. editors_choice: Y -> 1, N -> 0
# map() replaces each value using the dictionary; anything not in it becomes NaN,
# so fillna(0) handles that and astype(int) makes the column a clean integer column
df["editors_choice"] = df["editors_choice"].map({"Y": 1, "N": 0}).fillna(0).astype(int)

print("\nScore category counts:\n", df["score_category"].value_counts())
print("\nEditors choice counts:\n", df["editors_choice"].value_counts())

# ---------- Part 2: NumPy Analysis ----------

# 3. Yearly score growth using np.diff()
yearly_avg = df.groupby("release_year")["score"].mean()
years = yearly_avg.index.to_numpy()
avg_scores = yearly_avg.to_numpy()
# np.diff([a, b, c]) = [b-a, c-b] -> change from one year to the next.
# The result is 1 element shorter than the input, which is why we use years[1:] below.
score_growth = np.diff(avg_scores)

print("\nYearly score growth (year-over-year change in avg score):")
# zip() pairs each year (starting from the 2nd) with its growth value
# {g:+.4f} -> show 4 decimals and always print the sign (+ or -)
for yr, g in zip(years[1:], score_growth):
    print(f"  {yr}: {g:+.4f}")

# ---------- Part 3 & 4: Visualizations + Save ----------

# 4. Line graph - average score per release_year
plt.figure(figsize=(10, 5))
plt.plot(years, avg_scores, marker="o", color="darkorange")
plt.title("Average Score per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)
save("score_trend.png")
plt.show()

# 5. Stacked bar chart - score_category per release_year
# pd.crosstab builds a table: rows = release_year, columns = score_category,
# cells = number of games (this is the data a stacked bar chart needs)
category_counts = pd.crosstab(df["release_year"], df["score_category"])
# Reorder columns so the stack is always Average -> Good -> Excellent
# (the "if c in ..." part avoids an error if a category does not exist in the data)
category_counts = category_counts[
    [c for c in ["Average", "Good", "Excellent"] if c in category_counts.columns]
]
# kind="bar" + stacked=True -> each year's bar is split into the three categories
category_counts.plot(
    kind="bar",
    stacked=True,
    figsize=(12, 6),
    color={"Average": "#e07b7b", "Good": "#6fa8dc", "Excellent": "#93c47d"},
)
plt.title("Score Category Count per Release Year")
plt.xlabel("Release Year")
plt.ylabel("Number of Games")
plt.xticks(rotation=45)
plt.legend(title="Score Category")
save("score_category_stacked.png")
plt.show()

# 6. Histogram - distribution of score
# bins=20 -> the score range is split into 20 equal intervals;
# edgecolor draws a border so the bars are easy to tell apart
plt.figure(figsize=(10, 5))
plt.hist(df["score"].to_numpy(), bins=20, color="mediumpurple", edgecolor="black")
plt.title("Distribution of Scores")
plt.xlabel("Score")
plt.ylabel("Frequency")
save("score_distribution.png")
plt.show()

# ---------- Part 5: Insights ----------

print("\n" + "=" * 60)
print("INSIGHTS")
print("=" * 60)

# a) Years with highest scores
# sort_values(ascending=False) -> highest average first; head(3) -> top 3 years
top_years = yearly_avg.sort_values(ascending=False).head(3)
print("\n1. Years with the highest average scores:")
print(top_years.round(3))

# b) Did high scores increase over time?
# Keep only "Excellent" games, then count them in each year
excellent_per_year = (
    df[df["score_category"] == "Excellent"].groupby("release_year").size()
)
print("\n2. 'Excellent' games per year:")
print(excellent_per_year)
# np.polyfit(x, y, 1) fits a straight line (degree 1) through the points and returns
# [slope, intercept]; [0] takes the slope. Positive slope = scores rising over time.
trend_slope = np.polyfit(years, avg_scores, 1)[0]
print(
    f"\nTrend slope of average score: {trend_slope:+.4f} per year -> "
    + ("high scores increased over time." if trend_slope > 0
       else "scores did not increase over time.")
)

# c) Editors' choice vs score
# corr() gives the correlation coefficient between two columns:
# +1 = perfect positive relation, 0 = no relation, -1 = perfect negative relation
corr = df["editors_choice"].corr(df["score"])
print("\n3. Average score by editors_choice (0 = No, 1 = Yes):")
print(df.groupby("editors_choice")["score"].mean().round(3))
print(f"Correlation between editors_choice and score: {corr:.3f}")
if corr > 0.5:
    print("-> Strong positive correlation: Editors' Choice games score high.")
elif corr > 0.2:
    print("-> Moderate positive correlation.")
else:
    print("-> Weak correlation.")

print(f"\nAll graphs saved in the '{GRAPHS_DIR}/' folder.")
