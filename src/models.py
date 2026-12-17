import pandas as pd
from sklearn.linear_model import LogisticRegression 
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score

df = pd.read_pickle("data/model_data.pkl")
df = pd.get_dummies(df, columns = ["carrier", "origin"])

group_schedule = ["dep_hour", "dow", "distance", "crs_elapsed"]
for col in df.columns:
    if col.startswith("carrier_") or col.startswith("origin_"):
        group_schedule.append(col)
group_prev_airport = ["prev_arr_delay", "prev_known", "hour_departures"]
group_weather = ["temp_f", "wind_kt", "visibility", "precip_in"]

train = df[df["month"] <= 2]
test = df[df["month"] == 3]
y_train = train["arr_del15"]
y_test = test["arr_del15"]
print("train rows:", len(train), "test rows:", len(test))
print("delay rate train:", round(y_train.mean(), 3), "test:", round(y_test.mean(), 3))

def scores(y_true, prob):
    pred = (prob >= 0.5).astype(int)
    return (round(roc_auc_score(y_true, prob), 3), 
            round(average_precision_score(y_true, prob), 3),
            round(f1_score(y_true, pred), 3))
results = []

results.append(["Baseline: always say delayed", 0.5, round(y_test.mean(), 3),
                round(f1_score(y_test, [1] * len(y_test)), 3)])
hour_rate = train.groupby("dep_hour")["arr_del15"].mean()
prob = test["dep_hour"].map(hour_rate).fillna(y_train.mean())
a, p, f = scores(y_test, prob)
f = round(f1_score(y_test, (prob >= y_train.mean()).astype(int)),3)
results.append(["Baseline: average delay rate by hour", a, p, f])

all_features = group_schedule + group_prev_airport + group_weather

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(train[all_features])
X_test_scaled = scaler.transform(test[all_features])

logreg = LogisticRegression(class_weight = "balanced", max_iter = 1000)
logreg.fit(X_train_scaled, y_train)
logreg_prob = logreg.predict_proba(X_test_scaled)[:, 1]
results.append(["Logistic regression (all features)"] + list(scores(y_test, logreg_prob)))

hgb = HistGradientBoostingClassifier(class_weight = "balanced", random_state = 1)
hgb.fit(train[all_features], y_train)
hgb_prob = hgb.predict_proba(test[all_features])[:, 1]
results.append(["HistGradientBoosting (all features)"] + list(scores(y_test, hgb_prob)))

print("\nMODEL COMPARISON (tested on March)")
print(pd.DataFrame(results, columns = ["model", "ROC-AUC", "PR-AUC", "F1"]).to_string(index = False))

group_results = []
sets = [("schedule only", group_schedule), 
        ("schedule + previous flight/airport", group_schedule + group_prev_airport),
        ("schedule + weather", group_schedule + group_weather), 
        ("all three groups", all_features)]

for name, cols in sets:
    m = HistGradientBoostingClassifier(class_weight = "balanced", random_state = 1)
    m.fit(train[cols], y_train)
    group_results.append([name] + list(scores(y_test, m.predict_proba(test[cols])[:, 1])))
print("\nFEATURE GROUPS")
print(pd.DataFrame(group_results, columns = ["features", "ROC-AUC", "PR-AUC", "F1"]).to_string(index = False))

sample = test.sample(20000, random_state = 1)
imp = permutation_importance(hgb, sample[all_features], sample["arr_del15"], 
                             scoring = "roc_auc", n_repeats = 3, random_state = 1)
imp_table = pd.Series(imp.importances_mean, index = all_features).sort_values(ascending = False)
print("\nTOP 10 FEATURES (permutation importance, drop in ROC-AUC)")
print(imp_table.head(10).round(4))

raw = pd.read_pickle("data/model_data.pkl")
march = raw[raw["month"] == 3]. copy()
march["prob"] = hgb_prob
print("\nROC-AUC BY AIRLINE (HistGradientBoosting)")
for name, g in march.groupby("carrier"):
    print(name, round(roc_auc_score(g["arr_del15"], g["prob"]), 3))
print("\nROC-AUC BY AIRPORT (HistGradientBoosting)")
for name, g in march.groupby("origin"):
    print(name, round(roc_auc_score(g["arr_del15"], g["prob"]), 3))
    