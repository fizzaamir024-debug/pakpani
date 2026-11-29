import random
from sklearn.ensemble import RandomForestClassifier

# Generate fake historical data to train the AI
X_train = []
y_train = []

for _ in range(500):
    days = random.randint(1, 60)
    pressure = random.uniform(1.0, 4.0)
    ph = random.uniform(5.0, 9.0)
    # Fake logic: High pressure + many days since cleaning = failure
    failed = 1 if (pressure > 3.0 and days > 40) else 0
    X_train.append([days, pressure, ph])
    y_train.append(failed)

# Train the model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

def predict_failure(days_since_clean, current_pressure, current_ph):
    prob = model.predict_proba([[days_since_clean, current_pressure, current_ph]])[0][1]
    
    if prob > 0.7:
        return f"⚠️ AI PREDICTION: {int(prob*100)}% chance of membrane failure within 48 hours. Schedule cleaning immediately."
    elif prob > 0.4:
        return f"🔍 AI PREDICTION: {int(prob*100)}% risk of degradation. Monitor closely."
    else:
        return f"✅ AI PREDICTION: System healthy. Failure risk low ({int(prob*100)}%)."
