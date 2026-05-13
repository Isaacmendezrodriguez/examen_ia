import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# =====================================================
# 1. CARGAR DATASET LIMPIO
# =====================================================

df = pd.read_csv("dataset_limpio.csv")

# =====================================================
# 2. DEFINIR VARIABLES
# =====================================================

# Variable objetivo
y = df["riesgo_alto_48h"]

# Variables predictoras
X = df.drop(columns=["riesgo_alto_48h"])

# =====================================================
# 3. DIVISIÓN TRAIN / TEST
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# =====================================================
# 4. CREAR MODELO RANDOM FOREST
# =====================================================

modelo_rf = RandomForestClassifier(
    n_estimators=100,
    max_depth=6,
    random_state=42
)

# =====================================================
# 5. ENTRENAR MODELO
# =====================================================

modelo_rf.fit(X_train, y_train)

# =====================================================
# 6. PREDICCIONES
# =====================================================

y_pred = modelo_rf.predict(X_test)

# =====================================================
# 7. EVALUACIÓN
# =====================================================

accuracy = accuracy_score(y_test, y_pred)

print("Accuracy:", accuracy)

print("\nReporte de clasificación:")
print(classification_report(y_test, y_pred))

print("\nMatriz de confusión:")
print(confusion_matrix(y_test, y_pred))

# =====================================================
# 8. GUARDAR MODELO
# =====================================================

joblib.dump(modelo_rf, "modelo_random_forest.pkl")

print("\nModelo guardado correctamente.")