import os
import pickle
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression
# from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import matthews_corrcoef

def main() :
    # Load the data
    data = np.load("data_fit.npy", allow_pickle=True)
    target = np.load("target.npy", allow_pickle=True)

    # Preprocess the data
    mlb_encoder = MultiLabelBinarizer()
    min_max_scaler = MinMaxScaler()
    encoded_starter_types = mlb_encoder.fit_transform(data[:, 0])
    encoded_wild_types = mlb_encoder.transform(data[:, 6])
    encoded_data = np.hstack((encoded_starter_types, min_max_scaler.fit_transform(data[:, 1:6]),
                              encoded_wild_types, min_max_scaler.fit_transform(data[:, 7:])))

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
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)

if __name__ == "__main__" :
    main()

if False :
    ## SVM linear
    model = SVC(kernel='linear', random_state=42)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("Linear SVM MCC:", matthews_corrcoef(y_test, predictions))
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)

    ## SVM rbf
    model = SVC(kernel='rbf', random_state=42)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("RBF SVM MCC:", matthews_corrcoef(y_test, predictions))
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)

    ## SVM poly
    model = SVC(kernel='poly', degree=3, random_state=42)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("Poly SVM MCC:", matthews_corrcoef(y_test, predictions))
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)

    ## SVM sigmoid
    model = SVC(kernel='sigmoid', random_state=42)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    print("Sigmoid SVM MCC:", matthews_corrcoef(y_test, predictions))
    if matthews_corrcoef(y_test, predictions) > mcc :
        mcc = matthews_corrcoef(y_test, predictions)
        with open('model.pkl', 'wb') as f:
            pickle.dump(model, f)