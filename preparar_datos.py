import pandas as pd

INICIO = "2020-06-01"
FIN = "2020-08-29"
PORC_CALIBRACION = 0.70

def nacional_diario(ruta):
    df = pd.read_csv(ruta, parse_dates=["Fecha"]).set_index("Fecha").sort_index()
    #suma departamentos
    acumulado = df.sum(axis=1)
    # nuevos = acumulado(hoy) - acumulado(ayer)         
    return acumulado.diff()             

casos = nacional_diario("datos/confirmados.csv")
decesos = nacional_diario("datos/decesos.csv")

casos_suav = casos.rolling(7, center=True).mean()
decesos_suav = decesos.rolling(7, center=True).mean()

v = slice(INICIO, FIN)
out = pd.DataFrame({
    "fecha": casos[v].index.strftime("%Y-%m-%d"),
    "casos_nuevos": casos[v].astype(int).values,
    "casos_suavizados": casos_suav[v].round(1).values,
    "decesos_nuevos": decesos[v].astype(int).values,
    "decesos_suavizados": decesos_suav[v].round(1).values,
})
out.insert(0, "dia", range(1, len(out) + 1))
pico = out["casos_suavizados"].max()
out["casos_normalizados"] = (out["casos_suavizados"] / pico).round(4)
n_cal = round(len(out) * PORC_CALIBRACION)
out["fase"] = ["calibracion" if d <= n_cal else "validacion" for d in out["dia"]]

out.to_csv("datos/casos_reales.csv", index=False)

fila_pico = out.loc[out["casos_suavizados"].idxmax()]
total_c, total_d = out["casos_nuevos"].sum(), out["decesos_nuevos"].sum()
print(f"Dias en la ventana:{len(out)} ({INICIO} a {FIN})")
print(f"Calibracion: dias 1-{n_cal} Validacion: dias {n_cal+1}-{len(out)}")
print(f"Pico (prom. 7 dias): dia {fila_pico['dia']} ({fila_pico['fecha']}), {pico:.0f} casos/dia")
print(f"Casos en la ventana: {total_c}")
print(f"Decesos en la ventana: {total_d}")
print(f"Letalidad (decesos/casos): {total_d/total_c:.2%}")
print(f"Dias con 0 casos crudos: {(out['casos_nuevos'] == 0).sum()}")
