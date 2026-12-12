#Entrada:
#  datos/casos_reales.csv        
#  resultados/base.csv             (BehaviorSpace, formato "Table", medido en cada tick)
#Salida:
#  graficas/validacion.png         
#  resultados/metricas_validacion.csv
#Uso:  python validacion.py                      (usa resultados/base.csv)
#      python validacion.py otra_ruta.csv

import sys, os
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COL_CASOS = "casos-nuevos"
DIA_PICO_REAL_OBJETIVO = None  

def leer_behaviorspace(ruta):
    """Lee un CSV de BehaviorSpace (formato Table) saltando las lineas de encabezado."""
    with open(ruta, encoding="utf-8") as f:
        for i, linea in enumerate(f):
            if linea.startswith('"[run number]"') or linea.startswith("[run number]"):
                break
        else:
            sys.exit(f"No encontre la fila '[run number]' en {ruta}. "
                     "En BehaviorSpace hay que exportar en formato 'Table output'.")
    df = pd.read_csv(ruta, skiprows=i)
    df.columns = [c.strip() for c in df.columns]
    if COL_CASOS not in df.columns:
        sys.exit(f"No existe la columna '{COL_CASOS}'. Columnas encontradas: {list(df.columns)}")
    return df

def curvas_por_replica(df):
    """Devuelve una tabla dia x replica con los casos nuevos (dias 1..90)."""
    t = df.pivot_table(index="[step]", columns="[run number]", values=COL_CASOS)
    t = t.loc[t.index >= 1] 
    t.index.name = "dia"
    return t

def normalizar(curvas):
    """Suaviza cada replica con promedio movil de 7 dias (como la curva real)
    y la divide por su propio pico."""
    suav = curvas.rolling(7, center=True, min_periods=1).mean()
    return suav / suav.max()

# --- Programa ------------------------------------------------------------------
ruta_sim = sys.argv[1] if len(sys.argv) > 1 else "resultados/base.csv"
real = pd.read_csv("datos/casos_reales.csv").set_index("dia")
sim = normalizar(curvas_por_replica(leer_behaviorspace(ruta_sim)))

n_dias = min(len(real), len(sim))
real, sim = real.iloc[:n_dias], sim.iloc[:n_dias]
y = real["casos_normalizados"].values
n_rep = sim.shape[1]

media = sim.mean(axis=1).values
banda_inf = sim.quantile(0.025, axis=1).values     
banda_sup = sim.quantile(0.975, axis=1).values 
cal = (real["fase"] == "calibracion").values
val = ~cal

def nrmse(m):
    return np.sqrt(np.mean((media[m] - y[m]) ** 2))   

def cobertura(m):
    dentro = (y[m] >= banda_inf[m]) & (y[m] <= banda_sup[m])
    return dentro.mean() * 100

dia_pico_real = DIA_PICO_REAL_OBJETIVO or int(real["casos_suavizados"].idxmax())
picos_rep = sim.idxmax().astype(int).values           
media_pico = picos_rep.mean()
ic_pico = stats.t.interval(0.95, n_rep - 1, loc=media_pico, scale=stats.sem(picos_rep))
t_stat, p_val = stats.ttest_1samp(picos_rep, dia_pico_real)

metricas = pd.DataFrame([
    ("Replicas", n_rep, ""),
    ("NRMSE calibracion", round(nrmse(cal), 3), "fraccion de la altura del pico"),
    ("NRMSE validacion", round(nrmse(val), 3), "fraccion de la altura del pico"),
    ("NRMSE total", round(nrmse(np.ones(n_dias, bool)), 3), "fraccion de la altura del pico"),
    ("Cobertura validacion (%)", round(cobertura(val), 1), "dias reales dentro de la banda 95 %"),
    ("Cobertura total (%)", round(cobertura(np.ones(n_dias, bool)), 1), "dias reales dentro de la banda 95 %"),
    ("Dia del pico real", dia_pico_real, ""),
    ("Dia del pico simulado (media)", round(media_pico, 1), f"IC95 [{ic_pico[0]:.1f}, {ic_pico[1]:.1f}]"),
    ("Diferencia dia del pico", round(media_pico - dia_pico_real, 1), "dias (simulado - real)"),
    ("Prueba t dia del pico (p)", round(p_val, 4), "p > 0,05: no se rechaza que sean iguales"),
], columns=["indicador", "valor", "nota"])

os.makedirs("resultados", exist_ok=True)
os.makedirs("graficas", exist_ok=True)
metricas.to_csv("resultados/metricas_validacion.csv", index=False)
print(metricas.to_string(index=False))

dias = real.index.values
fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
ax.fill_between(dias, banda_inf, banda_sup, color="#4C78A8", alpha=0.25,
                label=f"Banda 95 % de {n_rep} réplicas")
ax.plot(dias, media, color="#4C78A8", lw=2.2, label="Media simulada")
ax.plot(dias, y, color="#E45756", lw=2.2, label="Real (Bolivia, prom. 7 días)")
corte = dias[cal][-1] + 0.5
ax.axvline(corte, color="gray", ls="--", lw=1)
ax.text(corte - 1, 1.08, "Calibración", ha="right", color="gray", fontsize=10)
ax.text(corte + 1, 1.08, "Validación", ha="left", color="gray", fontsize=10)
ax.set_ylim(0, 1.15)
ax.set_xlim(dias[0], dias[-1])
ax.set_xlabel("Día (1 = 1 de junio de 2020)")
ax.set_ylabel("Casos nuevos / pico")
ax.set_title("Validación: casos reales vs. simulados (curvas normalizadas)", loc="left", fontsize=13)
ax.text(0.99, 0.03,
        f"NRMSE validación = {nrmse(val):.3f}   Cobertura = {cobertura(val):.0f} %   "
        f"Pico: real día {dia_pico_real}, simulado día {media_pico:.0f}",
        transform=ax.transAxes, ha="right", fontsize=9, color="#333")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig("graficas/validacion.png")
print("\nGrafica guardada en graficas/validacion.png")
