import os
import pickle
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import matthews_corrcoef, roc_auc_score, roc_curve

import matplotlib.pyplot as plt

def main() :
    # Load the data
    data = np.load("data_fit.npy", allow_pickle=True)
    target = np.load("target.npy", allow_pickle=True)

    # Preprocess the data
    mlb_encoder = MultiLabelBinarizer()
    min_max_scaler = MinMaxScaler()

    ## Encode types
    all_types = np.concatenate([data[:, 0], data[:, 6]])  # starter types + wild types
    mlb_encoder.fit(all_types)
    encoded_starter_types = mlb_encoder.transform(data[:, 0])
    encoded_wild_types = mlb_encoder.transform(data[:, 6])
    
    ## Scale stats
    all_stats = np.hstack((data[:, 1:6], data[:, 7:]))
    scaled_stats = min_max_scaler.fit_transform(all_stats)
    starter_stats_scaled = scaled_stats[:, :5]
    wild_stats_scaled = scaled_stats[:, 5:]
    
    # Combine all features
    encoded_data = np.hstack((encoded_starter_types, starter_stats_scaled,
                              encoded_wild_types, wild_stats_scaled))

    # Save the fitted encoders and scalers
    with open('mlb_encoder.pkl', 'wb') as f:
        pickle.dump(mlb_encoder, f)
    with open('min_max_scaler.pkl', 'wb') as f:
        pickle.dump(min_max_scaler, f)

    # Split the data
    x_train, x_test, y_train, y_test = train_test_split(encoded_data, target, test_size=0.2, random_state=42)

    # Fit and evaluate models
    ## LDA
    model = LinearDiscriminantAnalysis()
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    mcc = matthews_corrcoef(y_test, predictions)
    print("LDA MCC:", mcc)
    with open('model.pkl', 'wb') as f:
        pickle.dump(model, f)

    ## Logistic Regression
    model = LogisticRegression(penalty="l2", C=1.0, solver="lbfgs",max_iter=1000, random_state=42)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("Logistic Regression MCC:", matthews_corrcoef(y_test, predictions))
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)

    ## Random Forest
    model = RandomForestClassifier(n_estimators=20, max_depth=10, random_state=42)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("Random Forest MCC:", matthews_corrcoef(y_test, predictions))
    print("ROC AUC:", roc_auc_score(y_test, predictions))
    fpr, tpr, thresholds = roc_curve(y_test, model.predict_proba(x_test)[:, 1])
    plt.plot(fpr, tpr)
    plt.xlabel("FPR")
    plt.ylabel("TPR")
    plt.title("ROC Curve")
    plt.savefig("roc_curve.png")
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)

if __name__ == "__main__" :
    main()