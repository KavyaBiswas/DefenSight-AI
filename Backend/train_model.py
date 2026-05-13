import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import IsolationForest
import joblib

# Load dataset
file_path = "data/kddcup.data_10_percent_corrected.csv"
df = pd.read_csv(file_path, header=None)

# Rename label column
label_column = 41
df.rename(columns={label_column: 'label'}, inplace=True)

# Convert labels
# 0 = normal
# 1 = anomaly

df['label'] = df['label'].apply(
    lambda x: 0 if x == 'normal.' else 1
)

# Encode categorical columns
for col in df.select_dtypes(include='object').columns:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])

# Features and labels
X = df.drop('label', axis=1)
y = df['label']

# Scale features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train Isolation Forest
model = IsolationForest(
    contamination=0.1,
    random_state=42
)

model.fit(X_scaled)

# Save model and scaler
joblib.dump(model, 'model.pkl')
joblib.dump(scaler, 'scaler.pkl')

print("✅ Model trained successfully!")