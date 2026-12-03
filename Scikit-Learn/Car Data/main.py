# Importing required libraries
import numpy as np                      # For numerical operations
import pandas as pd                     # For handling datasets

# Loading dataset
dataset = pd.read_csv("cardata.csv")            # Read CSV file
print(dataset.head())                           # Display first 5 rows

# Data cleaning
# Car_Name has 98 different names, so we drop it
dataset = dataset.drop('Car_Name', axis=1)

# Converting text columns (Fuel_Type, Seller_Type, Transmission) into numbers
# Example: Seller_Type -> Seller_Type_Individual (1 = Individual, 0 = Dealer)
dataset = pd.get_dummies(dataset, drop_first=True)

# Selecting features (X) and target (y)
# Target = Selling_Price (continuous number), so this is a REGRESSION problem
X = dataset.drop('Selling_Price', axis=1).values.astype(float)
y = dataset['Selling_Price'].values

# Display shape of data
print('-'*80)
print(f'Shape of X is {X.shape}\nShape of y is {y.shape}')

# Splitting dataset into training and testing sets
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0
)

print('-'*80)
print(f"Length of X_train: {len(X_train)}\nLength of X_test: {len(X_test)}")
print(f"Length of y_train: {len(y_train)}\nLength of y_test: {len(y_test)}")

# ------------------------------
# Feature Scaling
# ------------------------------
from sklearn.preprocessing import StandardScaler
sc = StandardScaler()

'''
Different features have different ranges:

Feature         Range
Kms_Driven      500-500000
Owner           0-3

Problem:
Large values dominate small values
Model becomes biased

Z = (X - Mean) / Standard Deviation
After scaling: Mean = 0, Standard deviation = 1
'''

# Fit on training data and transform
X_train = sc.fit_transform(X_train)
# Transform test data (important: do NOT fit again)
X_test = sc.transform(X_test)

# Selling_Price is also scaled (helps SVR, KNN etc.)
# R2 score does not change when y is scaled, so the % is still correct
sc_y = StandardScaler()
y_train = sc_y.fit_transform(y_train.reshape(-1, 1)).ravel()
y_test = sc_y.transform(y_test.reshape(-1, 1)).ravel()

# Metric used instead of accuracy_score (accuracy is only for classification)
# R2 Score in % : 100% = perfect prediction, 0% = as bad as guessing the average
from sklearn.metrics import r2_score

# To store each model's score for the final comparison
results = {}


# ==============================================================
# 1. Linear Regression
# ==============================================================
# Linear Regression fits a straight line (plane) through the data.
# It works well when the relationship is linear.

from sklearn.linear_model import LinearRegression
classifier = LinearRegression()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['Linear Regression'] = r2_score(y_test, y_pred)


# ==============================================================
# 2. Ridge Regression
# ==============================================================
# Ridge is Linear Regression with a penalty on large coefficients.
# It reduces overfitting.

from sklearn.linear_model import Ridge
classifier = Ridge()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['Ridge Regression'] = r2_score(y_test, y_pred)


# ==============================================================
# 3. K-Nearest Neighbors (KNN)
# ==============================================================
# KNN predicts the price by averaging the prices of the K most similar houses.

from sklearn.neighbors import KNeighborsRegressor
classifier = KNeighborsRegressor()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['KNN'] = r2_score(y_test, y_pred)


# ==============================================================
# 4. Support Vector Machine (SVR)
# ==============================================================
# SVR tries to fit the best line/curve within a margin of error.

from sklearn.svm import SVR
classifier = SVR()
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['SVM (SVR)'] = r2_score(y_test, y_pred)


# ==============================================================
# 5. Decision Tree
# ==============================================================
# Decision Tree splits data into branches based on feature values.
# It makes decisions like a flowchart.

from sklearn.tree import DecisionTreeRegressor
classifier = DecisionTreeRegressor(random_state=0)
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['Decision Tree'] = r2_score(y_test, y_pred)


# ==============================================================
# 6. Random Forest
# ==============================================================
# Random Forest builds multiple decision trees and combines their results.
# It improves accuracy and reduces overfitting.

from sklearn.ensemble import RandomForestRegressor
classifier = RandomForestRegressor(random_state=0)
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['Random Forest'] = r2_score(y_test, y_pred)


# ==============================================================
# 7. Gradient Boosting
# ==============================================================
# Gradient Boosting builds trees one after another.
# Each new tree corrects the mistakes of the previous trees.

from sklearn.ensemble import GradientBoostingRegressor
classifier = GradientBoostingRegressor(random_state=0)
print(classifier)

classifier.fit(X_train, y_train)
y_pred = classifier.predict(X_test)

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)
print("{:.0%}".format(r2_score(y_test, y_pred)))
results['Gradient Boosting'] = r2_score(y_test, y_pred)


# ==============================================================
# Final Comparison
# ==============================================================
print('\n'+'='*20+' Final Comparison (R2 Score %) '+'='*20)
for name, score in sorted(results.items(), key=lambda x: x[1], reverse=True):
    print("{:<20} {:.0%}".format(name, score))

best = max(results, key=results.get)
print("\nBest model: {} with {:.0%}".format(best, results[best]))
