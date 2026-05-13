import matplotlib.pyplot as plt
import pandas as pd

# =====================================================
# IMPORTANCIA DE VARIABLES
# =====================================================

importancias = mejor_modelo.feature_importances_

# Crear DataFrame
df_importancia = pd.DataFrame({
    "Variable": X.columns,
    "Importancia": importancias
})

# Ordenar
df_importancia = df_importancia.sort_values(
    by="Importancia",
    ascending=False
)

print(df_importancia)

# =====================================================
# GRÁFICA
# =====================================================

plt.figure(figsize=(10,6))

plt.barh(
    df_importancia["Variable"],
    df_importancia["Importancia"]
)

plt.xlabel("Importancia")
plt.ylabel("Variables")
plt.title("Feature Importance - Random Forest")

plt.gca().invert_yaxis()

plt.show()