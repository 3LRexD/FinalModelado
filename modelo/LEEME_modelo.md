# Modelo NetLogo: COVID-19 en Bolivia (primera ola, jun-ago 2020)

Archivo: `covid_bolivia.nlogox` (NetLogo 7.0.4). Lee `../datos/casos_reales.csv` para el grafico real vs simulado.

## Reglas (1 tick = 1 dia)
1. Movimiento: cada persona gira al azar y avanza `movilidad` patches. Con cuarentena activa se queda quieta con probabilidad `reduccion-movilidad`.
2. Enfermedad: el infectado suma un dia; al llegar a `duracion-infeccion` fallece con probabilidad `letalidad` o se recupera.
3. Contagio: un susceptible con k infectados en su patch se contagia con P = 1 - (1 - prob-contagio)^k.

## Parametros calibrados
| Parametro | Valor | Origen |
|---|---|---|
| num-agentes | 3000 | poblacion escalada (mundo 53 x 53 patches, con wrapping) |
| infectados-iniciales | 45 | calibrado: la ola ya estaba en ~32 % de su pico el 1 de junio |
| prob-contagio | 0.10 | calibrado con BehaviorSpace (experimento `calibracion_prob_contagio`, dias 1-63) |
| movilidad | 1.5 patches/dia | calibrado |
| duracion-infeccion | 14 dias | literatura |
| letalidad | 4.39 % | decesos / casos de la ventana (datos reales) |
| casos-reales-por-agente | 121 | casos reales / casos simulados en los dias 1-63 (solo para el grafico) |

Calibracion (NRMSE en dias 1-63, 10 replicas por valor): p=0.08: 0.261, p=0.09: 0.076, **p=0.10: 0.072**, p=0.11: 0.072, p=0.12: 0.086.

## Escenarios (selector `escenario`)
- Base: sin cambios.
- E1 cuarentena temprana: desde el dia 10 (~640 casos/dia reales), movilidad -50 %.
- E2 cuarentena tardia: desde el dia 40 (~1.250 casos/dia reales), movilidad -50 %.
- E3 vacunacion: 20 % de los susceptibles inmunes desde el dia 1 (vacuna 100 % efectiva).

## Experimentos BehaviorSpace (salida en `../resultados/`, formato Table)
`base`, `e1`, `e2`, `e3` (30 replicas c/u), `calibracion_prob_contagio` (5 valores x 10), `barrido_vacunacion` (0-40 % x 20).

Analisis: `python validacion.py` y `python escenarios.py` desde la raiz del repositorio.
