from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

import joblib

rf_model = joblib.load('rf_model.pkl')
svm_model = joblib.load('svm_model.pkl')
scaler = joblib.load('scaler.pkl')

@app.route('/')
def home():
    return render_template('index.html') 

@app.route('/predict', methods=['POST'])
def predict():
    data = request.form.to_dict()
    input_features = [float(data['age']), float(data['widal']), float(data['wright']),
                      float(data['glucose']), float(data['Hemoglobin']), float(data['HCT']),
                      float(data['rbcs']), float(data['WBCS']), float(data['Neutrophils']),
                      float(data['Lymphocytosis']), float(data['Eosinophilia']), float(data['B9']),
                      float(data['B12']), float(data['Ferritin']), float(data['FeSerum']),
                      float(data['TIBC']), float(data['CRP']), float(data['ESR']),
                      float(data['low_mcv']), float(data['mid_mcv']), float(data['high_mcv']),
                    ]
    # توقع باستخدام Random Forest
    rf_input = scaler.transform([input_features])
    rf_output = rf_model.predict_proba(rf_input)

    # توقع باستخدام SVM
    svm_input = scaler.transform(rf_output)
    prediction = svm_model.predict(svm_input)

    diseases = {0: 'tiffia',1: 'maltiya',
                2: 'diabetes',3: 'small_anemia',
                4: 'normal_anemia',5: 'high_anemia',
                6: 'iron_deficiency',7: 'low_B9',
                8: 'low_B12',9: 'bacterial_infection',
                10: 'viral_infection',11:'parasitic_infection',         
                
               }

    predicted_disease = diseases[prediction[0]]

    return jsonify({'prediction': predicted_disease})

if __name__ == '__main__':
    app.run(debug=True)
