import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
import pickle

np.random.seed(42)
hours = np.random.uniform(1, 10, 100)
attendance = np.random.uniform(50, 100, 100)
scores = 0.6 * hours * 10 + 0.4 * attendance + np.random.normal(0, 5, 100)

df = pd.DataFrame({
    'hours': hours,
    'attendance': attendance,
    'score': np.clip(scores, 0, 100)
})

X = df[['hours', 'attendance']]
y = df['score']

model = LinearRegression()
model.fit(X, y)

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Model trained and saved to model.pkl")
