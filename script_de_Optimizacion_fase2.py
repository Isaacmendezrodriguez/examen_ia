from sklearn.model_selection import GridSearchCV

# =====================================================
# GRID DE HIPERPARÁMETROS
# =====================================================

parametros = {
    "n_estimators": [50, 100, 200],
    "max_depth": [4, 6, 8, 10]
}

# =====================================================
# GRID SEARCH
# =====================================================

grid_search = GridSearchCV(
    estimator=RandomForestClassifier(random_state=42),
    param_grid=parametros,
    cv=5,
    scoring="accuracy",
    n_jobs=-1
)

# =====================================================
# ENTRENAMIENTO
# =====================================================

grid_search.fit(X_train, y_train)

# =====================================================
# MEJOR MODELO
# =====================================================

mejor_modelo = grid_search.best_estimator_

print("Mejores parámetros:")
print(grid_search.best_params_)

print("\nMejor accuracy:")
print(grid_search.best_score_)
