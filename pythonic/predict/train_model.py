import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
import joblib

data = pd.read_csv('data.csv')

X = data.drop('target', axis=1)  
y = data['target']                

y = y.map({
            'tiffia': 0, 'maltiya': 1, 'diabetes': 2,
            'small_anemia': 3, 'normal_anemia': 4, 'high_anemia': 5,
            'iron_deficiency': 6,'low_B9':7, 'low_B12':8,
            'bacterial_infection': 9, 'viral_infection': 10, 'parasitic infection': 11,           
          })


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

rf_model = RandomForestClassifier(n_estimators=100)
rf_model.fit(X_train, y_train)

# الحصول على التوقعات من Random Forest
rf_predictions_proba = rf_model.predict_proba(X_test)

# استخدام مخرجات Random Forest كمدخل لـ SVM
scaler = StandardScaler()
X_train_rf = scaler.fit_transform(rf_model.predict_proba(X_train))
X_test_rf = scaler.transform(rf_predictions_proba)

svm_model = SVC()
svm_model.fit(X_train_rf, y_train)

accuracy = svm_model.score(X_test_rf, y_test)
print(f"Accuracy of SVM: {accuracy * 100:.2f}%")

joblib.dump(rf_model, 'rf_model.pkl')
joblib.dump(svm_model, 'svm_model.pkl')
joblib.dump(scaler, 'scaler.pkl')