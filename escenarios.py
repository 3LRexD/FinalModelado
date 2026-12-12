#Compara los escenarios E1, E2 y E3 contra la linea base con las replicas de BehaviorSpace

#Entrada (un CSV de BehaviorSpace por escenario, formato "Table", medido en cada tick):
#  resultados/base.csv
#  resultados/e1.csv   (cuarentena temprana)
#  resultados/e2.csv   (cuarentena tardia)
#  resultados/e3.csv   (vacunacion)
#Salida:
#  resultados/comparacion_escenarios.csv
#  graficas/escenarios_curvas.png
#  graficas/escenarios_pico.png

import sys, os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ESCENARIOS = {                    
    "Base": "resultados/base.csv",
    "E1 Cuarentena temprana": "resultados/e1.csv",
    "E2 Cuarentena tardía": "resultados/e2.csv",
    "E3 Vacunación": "resultados/e3.csv",
}
COLORES = ["#555555", "#4C78A8", "#F58518", "#54A24B"]
COL_CASOS, COL_INF, COL_FALL = "casos-nuevos", "infectados", "fallecidos"

def leer_behaviorspace(ruta):
    with open(ruta, encoding="utf-8") as f:
        for i, linea in enumerate(f):
            if linea.startswith('"[run number]"') or linea.startswith("[run number]"):
                break
        else:
            sys.exit(f"No encontre '[run number]' en {ruta}. Exportar como 'Table output'.")
    df = pd.read_csv(ruta, skiprows=i)
    df.columns = [c.strip() for c in df.columns]
    faltan = [c for c in (COL_CASOS, COL_INF, COL_FALL) if c not in df.columns]
    if faltan:
        sys.exit(f"En {ruta} faltan las columnas {faltan}. Hay: {list(df.columns)}")
    return df[df["[step]"] >= 1]

def indicadores_por_replica(df):
    """Una fila por replica con los 4 indicadores del manual."""
    filas = []
    for run, g in df.groupby("[run number]"):
        g = g.sort_values("[step]")
        filas.append({
            "pico_infectados": g[COL_INF].max(),
            "dia_pico": int(g.loc[g[COL_INF].idxmax(), "[step]"]),
            "total_infectados": g[COL_CASOS].sum(),
            "fallecidos": g[COL_FALL].iloc[-1],
        })
    return pd.DataFrame(filas)

def ic95(x):
    x = np.asarray(x, float)
    if len(x) < 2 or x.std() == 0:
        return x.mean(), x.mean()
    return stats.t.interval(0.95, len(x) - 1, loc=x.mean(), scale=stats.sem(x))

datos, ind = {}, {}
for nombre, ruta in ESCENARIOS.items():
    if not os.path.exists(ruta):
        print(f"(Aviso) No existe {ruta}: se omite '{nombre}'")
        continue
    datos[nombre] = leer_behaviorspace(ruta)
    ind[nombre] = indicadores_por_replica(datos[nombre])
if "Base" not in ind:
    sys.exit("Falta resultados/base.csv: sin la linea base no hay comparacion.")

NOMBRES_IND = {
    "pico_infectados": "Pico de infectados",
    "dia_pico": "Día del pico",
    "total_infectados": "Total infectados",
    "fallecidos": "Fallecidos",
}
filas = []
base = ind["Base"]
for nombre, d in ind.items():
    for col, etiqueta in NOMBRES_IND.items():
        lo, hi = ic95(d[col])
        fila = {"escenario": nombre, "indicador": etiqueta, "replicas": len(d),
                "media": round(d[col].mean(), 1), "ic95_inf": round(lo, 1), "ic95_sup": round(hi, 1)}
        if nombre != "Base":
            dif = d[col].mean() - base[col].mean()
            fila["dif_vs_base"] = round(dif, 1)
            fila["dif_vs_base_%"] = round(100 * dif / base[col].mean(), 1) if base[col].mean() else np.nan
            fila["p_valor_t"] = round(stats.ttest_ind(d[col], base[col], equal_var=False).pvalue, 4)
        filas.append(fila)
tabla = pd.DataFrame(filas)
os.makedirs("resultados", exist_ok=True)
os.makedirs("graficas", exist_ok=True)
tabla.to_csv("resultados/comparacion_escenarios.csv", index=False)
pd.set_option("display.width", 160)
print(tabla.to_string(index=False))
print("\np_valor_t < 0,05: la diferencia con la base es estadisticamente significativa (prueba t de Welch).")

fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
for (nombre, df), color in zip(datos.items(), COLORES):
    t = df.pivot_table(index="[step]", columns="[run number]", values=COL_INF)
    ax.fill_between(t.index, t.quantile(0.025, axis=1), t.quantile(0.975, axis=1), color=color, alpha=0.15)
    ax.plot(t.index, t.mean(axis=1), color=color, lw=2.2, label=nombre)
ax.set_xlabel("Día (1 = 1 de junio de 2020)")
ax.set_ylabel("Infectados activos (agentes)")
ax.set_title("Escenarios: infectados activos (media y banda 95 %)", loc="left", fontsize=13)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("graficas/escenarios_curvas.png")

nombres = list(ind.keys())
medias = [ind[n]["pico_infectados"].mean() for n in nombres]
errores = [medias[i] - ic95(ind[n]["pico_infectados"])[0] for i, n in enumerate(nombres)]
fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
barras = ax.bar(nombres, medias, yerr=errores, capsize=6, color=COLORES[:len(nombres)])
for b, n, m in zip(barras, nombres, medias):
    txt = f"{m:.0f}"
    if n != "Base":
        txt += f"\n({100 * (m - medias[0]) / medias[0]:+.0f} %)"
    ax.text(b.get_x() + b.get_width() / 2, m * 0.5, txt, ha="center", color="white", fontsize=10, weight="bold")
ax.set_ylabel("Pico de infectados activos (agentes)")
ax.set_title("Altura del pico por escenario (media e IC 95 %)", loc="left", fontsize=13)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("graficas/escenarios_pico.png")
print("Graficas guardadas en graficas/escenarios_curvas.png y graficas/escenarios_pico.png")
