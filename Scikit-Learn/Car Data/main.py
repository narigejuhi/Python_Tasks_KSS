# ======================================================================
# Car Data - Selling Price Prediction (9 Regression Models)
# ======================================================================

# ----------------------------------------------------------------------
# Importing required libraries
# ----------------------------------------------------------------------
import numpy as np                                  # For numerical operations (arrays, maths)
import pandas as pd                                 # For handling datasets (tables)

# ----------------------------------------------------------------------
# Loading dataset
# ----------------------------------------------------------------------
dataset = pd.read_csv("cardata.csv")                # Read the CSV file into a table called dataset
print(dataset.head())                               # Display the first 5 rows to check the data

# ----------------------------------------------------------------------
# Data cleaning
# ----------------------------------------------------------------------
# Car_Name has 98 different names, so we drop it (too many unique text values)
dataset = dataset.drop('Car_Name', axis=1)          # axis=1 means drop a column (not a row)

# Converting text columns (Fuel_Type, Seller_Type, Transmission) into numbers
# Example: Seller_Type -> Seller_Type_Individual (1 = Individual, 0 = Dealer)
dataset = pd.get_dummies(dataset, drop_first=True)  # One-hot encode; drop_first removes a redundant column

# ----------------------------------------------------------------------
# Selecting features (X) and target (y)
# ----------------------------------------------------------------------
# Target = Selling_Price (continuous number), so this is a REGRESSION problem
X = dataset.drop('Selling_Price', axis=1).values.astype(float)   # X = every column except the price, as floats
y = dataset['Selling_Price'].values                               # y = the price column we want to predict

# Display shape of data
print('-'*80)                                                     # Print a separator line
print(f'Shape of X is {X.shape}\nShape of y is {y.shape}')        # Show (rows, columns) of X and y

# ----------------------------------------------------------------------
# Splitting dataset into training and testing sets
# ----------------------------------------------------------------------
from sklearn.model_selection import train_test_split              # Import the split function
X_train, X_test, y_train, y_test = train_test_split(              # Split data into 4 parts
    X, y, test_size=0.2, random_state=0                           # 20% for testing; random_state=0 = same split each run
)

print('-'*80)                                                     # Print a separator line
print(f"Length of X_train: {len(X_train)}\nLength of X_test: {len(X_test)}")   # Number of rows in X train/test
print(f"Length of y_train: {len(y_train)}\nLength of y_test: {len(y_test)}")   # Number of rows in y train/test

# ----------------------------------------------------------------------
# Feature Scaling
# ----------------------------------------------------------------------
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
from sklearn.preprocessing import StandardScaler    # Import the scaler
sc = StandardScaler()                               # Create a scaler object for the features

# Fit on training data and transform
X_train = sc.fit_transform(X_train)                 # Learn mean/std from training data, then scale it
# Transform test data (important: do NOT fit again)
X_test = sc.transform(X_test)                       # Scale test data using the TRAINING mean/std

# Selling_Price is also scaled (helps SVR, KNN etc.)
# R2 score does not change when y is scaled, so the % is still correct
sc_y = StandardScaler()                                                 # Create a separate scaler for the price
y_train = sc_y.fit_transform(y_train.reshape(-1, 1)).ravel()            # Reshape to 2D, scale, flatten back to 1D
y_test = sc_y.transform(y_test.reshape(-1, 1)).ravel()                  # Scale test prices with the training scaler

# Metric used instead of accuracy_score (accuracy is only for classification)
# R2 Score in % : 100% = perfect prediction, 0% = as bad as guessing the average
from sklearn.metrics import r2_score                # Import the R2 metric

# To store each model's score for the final comparison
results = {}                                        # Empty dictionary: {model name: R2 score}

# ======================================================================
# 1. Linear Regression
# ======================================================================
# Linear Regression fits a straight line (plane) through the data.
# It works well when the relationship is linear.

from sklearn.linear_model import LinearRegression  # Import the Linear Regression class
classifier = LinearRegression()                     # Create the model
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train the model on training data
y_pred = classifier.predict(X_test)                 # Predict prices for the test data

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a % with 2 decimals
results['Linear Regression'] = r2_score(y_test, y_pred)    # Save the score for the final comparison

# ======================================================================
# 2. Ridge Regression
# ======================================================================
# Ridge is Linear Regression with a penalty on large coefficients.
# It reduces overfitting.

from sklearn.linear_model import Ridge             # Import the Ridge class
classifier = Ridge()                                # Create the model (default alpha=1.0)
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train the model
y_pred = classifier.predict(X_test)                 # Predict test prices

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['Ridge Regression'] = r2_score(y_test, y_pred)     # Save the score

# ======================================================================
# 3. K-Nearest Neighbors (KNN)
# ======================================================================
# KNN predicts the price by averaging the prices of the K most similar cars.

from sklearn.neighbors import KNeighborsRegressor  # Import the KNN regressor
classifier = KNeighborsRegressor()                  # Create the model (default K=5)
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # "Train" = KNN just stores the training data
y_pred = classifier.predict(X_test)                 # For each test car, average the 5 nearest cars' prices

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['KNN'] = r2_score(y_test, y_pred)                  # Save the score

# ======================================================================
# 4. Support Vector Machine (SVR)
# ======================================================================
# SVR tries to fit the best line/curve within a margin of error.

from sklearn.svm import SVR                         # Import the Support Vector Regressor
classifier = SVR()                                  # Create the model (default RBF kernel)
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train the model
y_pred = classifier.predict(X_test)                 # Predict test prices

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['SVM (SVR)'] = r2_score(y_test, y_pred)            # Save the score

# ======================================================================
# 5. Decision Tree
# ======================================================================
# Decision Tree splits data into branches based on feature values.
# It makes decisions like a flowchart.

from sklearn.tree import DecisionTreeRegressor     # Import the Decision Tree regressor
classifier = DecisionTreeRegressor(random_state=0)  # Create the model; random_state=0 = repeatable result
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train the tree
y_pred = classifier.predict(X_test)                 # Predict test prices

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['Decision Tree'] = r2_score(y_test, y_pred)        # Save the score

# ======================================================================
# 6. Random Forest
# ======================================================================
# Random Forest builds multiple decision trees and combines their results.
# It improves accuracy and reduces overfitting.

from sklearn.ensemble import RandomForestRegressor # Import the Random Forest regressor
classifier = RandomForestRegressor(random_state=0)  # Create the model (default 100 trees)
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train all the trees
y_pred = classifier.predict(X_test)                 # Average the trees' predictions

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['Random Forest'] = r2_score(y_test, y_pred)        # Save the score

# ======================================================================
# 7. Gradient Boosting
# ======================================================================
# Gradient Boosting builds trees one after another.
# Each new tree corrects the mistakes of the previous trees.

from sklearn.ensemble import GradientBoostingRegressor     # Import the Gradient Boosting regressor
classifier = GradientBoostingRegressor(random_state=0)      # Create the model; random_state=0 = repeatable
print(classifier)                                           # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train the trees one by one
y_pred = classifier.predict(X_test)                 # Predict test prices

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['Gradient Boosting'] = r2_score(y_test, y_pred)    # Save the score

# ======================================================================
# 8. Lasso Regression
# ======================================================================
# Lasso is Linear Regression with an L1 penalty.
# The penalty can shrink weak features' coefficients to exactly 0,
# so it also works as automatic feature selection.

from sklearn.linear_model import Lasso              # Import the Lasso class
classifier = Lasso(alpha=0.01)                      # Create the model; alpha = penalty strength (bigger = more shrinking)
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train the model
y_pred = classifier.predict(X_test)                 # Predict test prices

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['Lasso Regression'] = r2_score(y_test, y_pred)     # Save the score

# ======================================================================
# 9. Extra Trees
# ======================================================================
# Extra Trees (Extremely Randomized Trees) builds many decision trees,
# like Random Forest, but picks the split points randomly.
# This makes it faster and often reduces overfitting further.

from sklearn.ensemble import ExtraTreesRegressor    # Import the Extra Trees regressor
classifier = ExtraTreesRegressor(random_state=0)    # Create the model; random_state=0 = repeatable
print(classifier)                                   # Show the model and its settings

classifier.fit(X_train, y_train)                    # Train all the trees
y_pred = classifier.predict(X_test)                 # Average the trees' predictions

print('\n'+'-'*20+'R2 Score on the Test set'+'-'*20)       # Print a heading line
print("{:.2%}".format(r2_score(y_test, y_pred)))           # Print R2 as a %
results['Extra Trees'] = r2_score(y_test, y_pred)          # Save the score

# ======================================================================
# Final Comparison
# ======================================================================
print('\n'+'='*20+' Final Comparison (R2 Score %) '+'='*20)         # Print a heading line
for name, score in sorted(results.items(), key=lambda x: x[1], reverse=True):   # Loop models, best score first
    print("{:<20} {:.2%}".format(name, score))                     # Name left-aligned in 20 chars, then score

best = max(results, key=results.get)                               # Find the model name with the highest score
print("\nBest model: {} with {:.2%}".format(best, results[best])) # Print the best model and its score
