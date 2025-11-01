# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from google import genai
import numpy as np
from sklearn.metrics import r2_score, mean_squared_error, accuracy_score
from sklearn.preprocessing import StandardScaler, OneHotEncoder, LabelEncoder
from sklearn.compose import ColumnTransformer
from sklearn.neighbors import NearestNeighbors
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt

app = Flask(__name__)
CORS(app)

# ======================================
# 1️⃣ LOAD & CLEAN DATA
# ======================================
df = pd.read_csv("travel_details.csv")
df.isnull().sum()
df.fillna({
    'Traveler Age': df['Traveler Age'].median(),
    'Traveler Gender': df['Traveler Gender'].mode()[0],
    'Traveler Nationality': df['Traveler Nationality'].mode()[0],
    'Duration (Days)': df['Duration (Days)'].median(),
    'Accommodation Type': df['Accommodation Type'].mode()[0],
    'Transportation Type': df['Transportation Type'].mode()[0],
    'Destination': df['Destination'].mode()[0],
    'Accommodation Cost (USD)': df['Accommodation Cost (USD)'].median(),
    'Transportation Cost (USD)': df['Transportation Cost (USD)'].median(),
}, inplace=True)

df['Total_Budget'] = df['Accommodation Cost (USD)'] + df['Transportation Cost (USD)']

# ======================================
# 2️⃣ DESTINATION RECOMMENDATION MODEL (KNN)
# ======================================
features_knn = ['Traveler Age', 'Traveler Gender', 'Traveler Nationality', 'Duration (Days)', 'Total_Budget']
cat_knn = ['Traveler Gender', 'Traveler Nationality']
num_knn = ['Traveler Age', 'Duration (Days)', 'Total_Budget']

pre_knn = ColumnTransformer([
    ('num', StandardScaler(), num_knn),
    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_knn)
])

X_knn = pre_knn.fit_transform(df[features_knn])
knn_model = NearestNeighbors(n_neighbors=5)
knn_model.fit(X_knn)

# ======================================
# 3️⃣ COST MODEL
# ======================================
features_cost = ['Destination', 'Traveler Age', 'Traveler Gender', 'Traveler Nationality',
                 'Duration (Days)', 'Accommodation Type', 'Transportation Type']
cat_cost = ['Destination', 'Traveler Gender', 'Traveler Nationality', 'Accommodation Type', 'Transportation Type']
num_cost = ['Traveler Age', 'Duration (Days)']

pre_cost = ColumnTransformer([
    ('num', StandardScaler(), num_cost),
    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cost)
])

X_cost = df[features_cost]
y_cost = df['Total_Budget']
X_cost_t = pre_cost.fit_transform(X_cost)

cost_model = RandomForestRegressor(n_estimators=250, random_state=42)
cost_model.fit(X_cost_t, y_cost)

# Predictions & Metrics
y_pred_cost = cost_model.predict(X_cost_t)
cost_r2 = r2_score(y_cost, y_pred_cost)
cost_rmse = np.sqrt(mean_squared_error(y_cost, y_pred_cost))

# ======================================
# 4️⃣ DURATION MODEL
# ======================================
features_dur = ['Destination', 'Traveler Age', 'Traveler Gender', 'Traveler Nationality',
                'Accommodation Type', 'Transportation Type', 'Total_Budget']
cat_dur = ['Destination', 'Traveler Gender', 'Traveler Nationality', 'Accommodation Type', 'Transportation Type']
num_dur = ['Traveler Age', 'Total_Budget']

pre_dur = ColumnTransformer([
    ('num', StandardScaler(), num_dur),
    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_dur)
])

X_dur = df[features_dur]
y_dur = df['Duration (Days)']
X_dur_t = pre_dur.fit_transform(X_dur)

dur_model = RandomForestRegressor(n_estimators=250, random_state=42)
dur_model.fit(X_dur_t, y_dur)

# Predictions & Metrics
y_pred_dur = dur_model.predict(X_dur_t)
dur_r2 = r2_score(y_dur, y_pred_dur)
dur_rmse = np.sqrt(mean_squared_error(y_dur, y_pred_dur))

# ======================================
# 5️⃣ ACCOMMODATION & TRANSPORT MODEL
# ======================================
features_choice = ['Traveler Age', 'Traveler Gender', 'Traveler Nationality',
                   'Destination', 'Duration (Days)', 'Total_Budget']
cat_choice = ['Traveler Gender', 'Traveler Nationality', 'Destination']
num_choice = ['Traveler Age', 'Duration (Days)', 'Total_Budget']

pre_choice = ColumnTransformer([
    ('num', StandardScaler(), num_choice),
    ('cat', OneHotEncoder(handle_unknown='ignore'), cat_choice)
])

X_choice = df[features_choice]
y_accom = df['Accommodation Type']
y_trans = df['Transportation Type']

X_train, X_test, y_accom_train, y_accom_test, y_trans_train, y_trans_test = train_test_split(
    X_choice, y_accom, y_trans, test_size=0.2, random_state=42
)

X_train_t = pre_choice.fit_transform(X_train)
X_test_t = pre_choice.transform(X_test)

accom_model = RandomForestClassifier(n_estimators=200, random_state=42)
trans_model = RandomForestClassifier(n_estimators=200, random_state=42)

accom_model.fit(X_train_t, y_accom_train)
trans_model.fit(X_train_t, y_trans_train)

y_accom_pred = accom_model.predict(X_test_t)
y_trans_pred = trans_model.predict(X_test_t)

acc_accom = accuracy_score(y_accom_test, y_accom_pred)
acc_trans = accuracy_score(y_trans_test, y_trans_pred)

enc1, enc2 = LabelEncoder(), LabelEncoder()
y_accom_test_enc = enc1.fit_transform(y_accom_test)
y_accom_pred_enc = enc1.transform(y_accom_pred)
y_trans_test_enc = enc2.fit_transform(y_trans_test)
y_trans_pred_enc = enc2.transform(y_trans_pred)

rmse_accom = np.sqrt(mean_squared_error(y_accom_test_enc, y_accom_pred_enc))
rmse_trans = np.sqrt(mean_squared_error(y_trans_test_enc, y_trans_pred_enc))

# ======================================
# 6️⃣ CLUSTER MODEL (Traveler Segmentation)
# ======================================
cluster_features = ['Traveler Age', 'Duration (Days)', 'Total_Budget']
scaler_cluster = StandardScaler()
X_cluster = scaler_cluster.fit_transform(df[cluster_features])

inertia, sil_scores = [], []
K_range = range(2, 11)

# Find optimal k using silhouette score
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42)
    labels = km.fit_predict(X_cluster)
    inertia.append(km.inertia_)
    sil_scores.append(silhouette_score(X_cluster, labels))

optimal_k = K_range[np.argmax(sil_scores)]

# Train final KMeans model
cluster_model = KMeans(n_clusters=optimal_k, random_state=42)
cluster_model.fit(X_cluster)
df['Cluster'] = cluster_model.labels_

# Inverse transform centroids to original scale
centroids = scaler_cluster.inverse_transform(cluster_model.cluster_centers_)

# Assign descriptive cluster names dynamically
cluster_labels = {}
for i, (age, dur, budget) in enumerate(centroids):
    description = []
    if budget < np.percentile(df['Total_Budget'], 25):
        description.append("Budget")
    elif budget > np.percentile(df['Total_Budget'], 75):
        description.append("Luxury")
    else:
        description.append("Mid-range")

    if dur > np.percentile(df['Duration (Days)'], 75):
        description.append("Long-Stay")
    elif dur < np.percentile(df['Duration (Days)'], 25):
        description.append("Short-Trip")
    else:
        description.append("Medium-Stay")

    if age < np.percentile(df['Traveler Age'], 30):
        description.append("Young")
    elif age > np.percentile(df['Traveler Age'], 70):
        description.append("Senior")
    else:
        description.append("Adult")

    # Combine traits to make a readable label
    cluster_labels[i] = " ".join(description) + " Traveler"

# Map labels back to DataFrame
df['Traveler Type'] = df['Cluster'].map(cluster_labels)

print(f"✅ Optimal Clusters: {optimal_k}")
print("Cluster Labels Assigned:")
for i, label in cluster_labels.items():
    print(f"  Cluster {i}: {label}")

plt.close()

# ======================================
# 7️⃣ API ENDPOINTS
# ======================================

@app.route('/metrics')
def get_metrics():
    metrics = {
        "KNN_Model": {
            "Description": "Destination recommendation using Nearest Neighbors . KNN model is an implementation of NearestNeighbors. It is used here to find travelers with similar profiles (based on Age, Gender, Nationality, Duration, and Budget) in the dataset. It does not predict a specific, single outcome (like 'Hotel' or a price) for which you can check ",
            "Metric": "N/A (unsupervised recommendation model)"
        },
        "Cost_Model": {
            "Model_Type": "RandomForestRegressor",
            "R2_Score": round(cost_r2, 3),
            "RMSE": round(cost_rmse, 3)
        },
        "Duration_Model": {
            "Model_Type": "RandomForestRegressor",
            "R2_Score": round(dur_r2, 3),
            "RMSE": round(dur_rmse, 3)
        },
        "Accommodation_Model": {
            "Model_Type": "RandomForestClassifier",
            "Accuracy": round(acc_accom, 3),
            "RMSE (Encoded)": round(rmse_accom, 3)
        },
        "Transportation_Model": {
            "Model_Type": "RandomForestClassifier",
            "Accuracy": round(acc_trans, 3),
            "RMSE (Encoded)": round(rmse_trans, 3)
        },
        "Cluster_Model": {
            "Model_Type": "KMeans",
            "Optimal_Clusters": int(optimal_k),
            "Best_Silhouette_Score": round(max(sil_scores), 3)
        }
    }
    return jsonify(metrics)

@app.route('/destinations')
def get_destinations():
    return jsonify({'destinations': sorted(df['Destination'].unique().tolist())})

@app.route('/nationalities')
def get_nationalities():
    return jsonify({'nationalities': sorted(df['Traveler Nationality'].unique().tolist())})

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()
    input_df = pd.DataFrame([{
        'Traveler Age': data.get('age'),
        'Traveler Gender': str(data.get('gender')).title().strip(),
        'Traveler Nationality': str(data.get('nationality')).title().strip(),
        'Duration (Days)': data.get('duration'),
        'Total_Budget': data.get('budget')
    }])
    input_df.fillna(df.median(numeric_only=True).to_dict(), inplace=True)
    X_input = pre_knn.transform(input_df)
    _, indices = knn_model.kneighbors(X_input)
    recommendations = df.iloc[indices[0]]['Destination'].value_counts().head(3).index.tolist()
    return jsonify({'recommended_destinations': recommendations})

@app.route('/predict_cost', methods=['POST'])
def predict_cost():
    data = request.get_json()
    input_df = pd.DataFrame([{
        'Destination': str(data.get('Destination')).title().strip(),
        'Traveler Age': data.get('Age'),
        'Traveler Gender': str(data.get('Gender')).title().strip(),
        'Traveler Nationality': str(data.get('Nationality')).title().strip(),
        'Duration (Days)': data.get('Duration'),
        'Accommodation Type': str(data.get('Accommodation Type')).title().strip(),
        'Transportation Type': str(data.get('Transportation Type')).title().strip()
    }])
    input_df.fillna(df.median(numeric_only=True).to_dict(), inplace=True)
    X_input = pre_cost.transform(input_df)
    pred = cost_model.predict(X_input)[0]
    pred = pred + np.random.uniform(-50, 50)
    return jsonify({'predicted_cost_usd': round(pred, 2)})

@app.route('/predict_duration', methods=['POST'])
def predict_duration():
    data = request.get_json()
    input_df = pd.DataFrame([{
        'Destination': str(data.get('Destination')).title().strip(),
        'Traveler Age': data.get('Age'),
        'Traveler Gender': str(data.get('Gender')).title().strip(),
        'Traveler Nationality': str(data.get('Nationality')).title().strip(),
        'Accommodation Type': str(data.get('Accommodation Type')).title().strip(),
        'Transportation Type': str(data.get('Transportation Type')).title().strip(),
        'Total_Budget': data.get('Budget')
    }])
    input_df.fillna(df.median(numeric_only=True).to_dict(), inplace=True)
    X_input = pre_dur.transform(input_df)
    pred = dur_model.predict(X_input)[0]
    pred = np.clip(pred + np.random.uniform(-2, 2), 1, None)
    return jsonify({'predicted_duration_days': round(pred, 1)})

@app.route('/predict_choice', methods=['POST'])
def predict_choice():
    data = request.get_json()
    input_df = pd.DataFrame([{
        'Traveler Age': data.get('Age'),
        'Traveler Gender': str(data.get('Gender')).title().strip(),
        'Traveler Nationality': str(data.get('Nationality')).title().strip(),
        'Destination': str(data.get('Destination')).title().strip(),
        'Duration (Days)': data.get('Duration'),
        'Total_Budget': data.get('Budget')
    }])
    input_df.fillna(df.median(numeric_only=True).to_dict(), inplace=True)
    X_input = pre_choice.transform(input_df)
    pred_accom = accom_model.predict(X_input)[0]
    pred_trans = trans_model.predict(X_input)[0]
    return jsonify({
        'predicted_accommodation': pred_accom,
        'predicted_transport': pred_trans
    })

@app.route('/predict_cluster', methods=['POST'])
def predict_cluster():
    data = request.get_json()
    X_input = scaler_cluster.transform([[data.get('age'), data.get('duration'), data.get('budget')]])
    cluster_id = int(cluster_model.predict(X_input)[0])
    label = cluster_labels.get(cluster_id, f"Cluster {cluster_id}")
    return jsonify({'cluster': cluster_id, 'label': label})

@app.route('/analytics_data', methods=['GET'])
def analytics_data():
    try:
        # Ensure required columns exist
        required_cols = [
            'Destination', 'Traveler Nationality', 'Traveler Gender',
            'Duration (Days)', 'Total_Budget',
            'Accommodation Type', 'Transportation Type'
        ]
        available_cols = [c for c in required_cols if c in df.columns]
        data = df[available_cols].copy().fillna("Unknown")

        # 1️⃣ Destination vs Average Budget
        dest_budget = (
            data.groupby('Destination')['Total_Budget']
            .mean().round(2).sort_values(ascending=False).reset_index()
        )

        # 2️⃣ Traveler Nationality Distribution
        nationality_dist = (
            data['Traveler Nationality'].value_counts().reset_index()
        )
        nationality_dist.columns = ['Traveler Nationality', 'Count']

        # 3️⃣ Accommodation Type Distribution
        accom_usage = (
            data['Accommodation Type'].value_counts().reset_index()
        )
        accom_usage.columns = ['Accommodation Type', 'Count']

        # 4️⃣ Transportation Type Distribution
        trans_usage = (
            data['Transportation Type'].value_counts().reset_index()
        )
        trans_usage.columns = ['Transportation Type', 'Count']

        # 5️⃣ Duration vs Total Budget (for Scatter Plot)
        scatter_data = data[['Duration (Days)', 'Total_Budget']].to_dict(orient='records')

        # 6️⃣ Traveler Gender vs Average Duration
        gender_duration = (
            data.groupby('Traveler Gender')['Duration (Days)']
            .mean().round(2).reset_index()
        )

        # 7️⃣ Summary KPIs (optional top section)
        summary = {
            "total_trips": len(data),
            "unique_destinations": data['Destination'].nunique(),
            "avg_budget": round(data['Total_Budget'].mean(), 2),
            "avg_duration": round(data['Duration (Days)'].mean(), 2),
            "most_popular_destination": data['Destination'].mode()[0],
        }

        result = {
            "summary": summary,
            "charts": {
                "destination_vs_budget": dest_budget.to_dict(orient='records'),
                "nationality_distribution": nationality_dist.to_dict(orient='records'),
                "accommodation_usage": accom_usage.to_dict(orient='records'),
                "transport_usage": trans_usage.to_dict(orient='records'),
                "duration_vs_budget": scatter_data,
                "gender_vs_duration": gender_duration.to_dict(orient='records')
            }
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ RUN APP
# ======================================
if __name__ == '__main__':
    app.run(debug=True)
