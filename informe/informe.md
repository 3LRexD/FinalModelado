## 1. Introducción

**Sistema real:** la primera ola de COVID-19 en Bolivia, durante 90 días (1 de junio al 29 de agosto de 2020).

**Propósito:** averiguar cuánto cambia el pico de contagios si se reduce el contacto antes o después, o si una parte de la población es inmune.

**Enfoque:** modelo basado en agentes en NetLogo, documentado con el protocolo ODD, con repeticiones en BehaviorSpace y análisis estadístico en Python. Un modelo de agentes permite representar contactos locales y azar individual, y cambiar la movilidad de las personas para probar intervenciones.

**Hipótesis:** (H1) reducir el contacto antes baja y retrasa el pico más que hacerlo tarde; (H2) vacunar a una parte de la población lo baja aún más.

## 2. Datos

**Fuente:** repositorio covid19-bolivia de Mauricio Foronda, series de tiempo basadas en datos oficiales (https://github.com/mauforonda/covid19-bolivia), archivos `confirmados.csv` y `decesos.csv`. Descargados en diciembre de 2026.

**Preparación** (`preparar_datos.py`):

1. Se suman los departamentos para obtener el total nacional acumulado.
2. Los casos nuevos son la diferencia entre días consecutivos.
3. Se suaviza con un promedio móvil centrado de 7 días.
4. Se normaliza dividiendo por el pico.
5. Los días 1 a 63 (70 %) se usan para calibrar y los días 64 a 90 (30 %) para validar.

| Indicador de la ventana | Valor |
|---|---|
| Días | 90 |
| Casos confirmados | 105.372 |
| Decesos | 4.625 |
| Letalidad (decesos / casos) | 4,39 % |
| Pico (promedio de 7 días) | 1.702 casos por día, 19 de julio (día 49) |

## 3. Variables y parámetros

| Tipo | Variable | Valor | Origen |
|---|---|---|---|
| Entrada | Número de agentes | 3.000 | Población simulada |
| Entrada | Infectados iniciales | 45 | Calibración |
| Entrada | Probabilidad de contagio | 0,10 | Calibración |
| Entrada | Movilidad | 1,5 celdas por día | Calibración |
| Entrada | Duración de la infección | 14 días | Literatura |
| Entrada | Letalidad | 4,39 % | Datos de la ventana |
| Estado | S, I, R, D | por agente | Modelo |
| Salida | Casos nuevos por día | por réplica | Se compara con los datos |
| Salida | Pico y día del pico | por réplica | Se compara entre escenarios |

## 4. Modelo

{{ODD}}

## 5. Calibración y validación

### 5.1 Calibración

Se probaron cinco valores de `prob-contagio` con 10 réplicas cada uno y se midió el error normalizado (NRMSE) en los días 1 a 63.

| prob-contagio | 0,08 | 0,09 | 0,10 | 0,11 | 0,12 |
|---|---|---|---|---|---|
| NRMSE | 0,261 | 0,076 | 0,072 | 0,072 | 0,086 |

Se eligió 0,10.

### 5.2 Validación

Con los parámetros fijos se corrieron 30 réplicas. Cada curva se suavizó igual que la real y se dividió por su propio pico, de modo que **se valida la forma de la ola**. La banda del 95 % va del percentil 2,5 al 97,5 de las réplicas.

![Figura 1. Casos reales frente a simulados](../graficas/validacion.png)

| Indicador | Resultado | Criterio | ¿Se cumple? |
|---|---|---|---|
| NRMSE en validación | 0,079 (7,9 % de la altura del pico) | Lo más bajo posible | Sí, error bajo |
| NRMSE en calibración | 0,069 | Referencia | Similar al de validación |
| Días reales dentro de la banda (validación) | 100 % | 80 % o más | Sí |
| Días reales dentro de la banda (total) | 98,9 % | 80 % o más | Sí |
| Día del pico | Real 49; simulado 56,3 (IC 95 %: 51,4 a 61,1) | Pocos días de diferencia | Parcial: 7,3 días tarde |
| Prueba t del día del pico | p = 0,0049 | p > 0,05 | **No**: la diferencia es significativa |

**Lectura:** el modelo reproduce bien la forma general de la ola, pero ubica el pico alrededor de una semana más tarde. La banda es ancha, lo que facilita que la curva real quede dentro, así que la cobertura no debe leerse sola.

**Comprobación de magnitud:** el total simulado en los 90 días (864,8 casos) multiplicado por 121 da unos 104.600, frente a 105.372 reales. El factor se ajustó con los días 1 a 63; en los días 64 a 90 la diferencia es de alrededor del 3 %.

## 6. Experimentación

Cada escenario se corrió con 30 réplicas y se comparó con la línea base mediante la prueba t de Welch.

| Escenario | Cambio en el modelo |
|---|---|
| Base | Ninguno |
| E1 Cuarentena temprana | Desde el día 10 (unos 640 casos reales por día), la movilidad baja 50 % |
| E2 Cuarentena tardía | La misma reducción desde el día 40 (unos 1.250 casos por día) |
| E3 Vacunación | El 20 % de los susceptibles es inmune desde el día 1 |

![Figura 2. Infectados activos por escenario](../graficas/escenarios_curvas.png)

![Figura 3. Altura del pico por escenario](../graficas/escenarios_pico.png)

| Indicador (media en agentes) | Base | E1 | E2 | E3 |
|---|---|---|---|---|
| Pico de infectados activos | 199,3 | 134,4 (−32,5 %) | 178,8 (−10,3 %) | 62,9 (−68,4 %) |
| Valor p del pico | — | < 0,001 | 0,060 | < 0,001 |
| Día del pico | 62,5 | 55,4 | 47,7 | 24,5 |
| Valor p del día | — | 0,057 | < 0,001 | < 0,001 |
| Total de infectados | 864,8 | 617,8 (−28,6 %) | 790,6 (−8,6 %) | 259,9 (−69,9 %) |
| Valor p del total | — | < 0,001 | 0,072 | < 0,001 |
| Fallecidos | 33,2 | 25,8 (−22,2 %) | 32,2 (−2,8 %) | 12,7 (−61,7 %) |
| Valor p de fallecidos | — | 0,002 | 0,710 | < 0,001 |

### 6.1 Contraste de hipótesis

- **H1, altura del pico: se apoya.** E1 baja el pico un 32,5 % y sus intervalos de confianza (122,7 a 146,2) no se cruzan con los de E2 (165,1 a 192,5).
- **H1, retraso del pico: no se apoya.** E1 no retrasó el pico; el día medio fue incluso anterior, sin diferencia significativa (p = 0,057).
- **Cuarentena tardía: efecto no demostrado.** En pico, total y fallecidos, E2 no difiere significativamente de la base con 30 réplicas.
- **H2: se apoya** bajo los supuestos del escenario (inmunidad total desde el primer día).

### 6.2 Sensibilidad a la cobertura de vacunación

Barrido de 20 réplicas por valor.

| Inmunes al inicio | 0 % | 10 % | 20 % | 30 % | 40 % |
|---|---|---|---|---|---|
| Pico de infectados | 198,6 | 106,3 | 66,1 | 49,9 | 47,4 |
| Total de infectados | 890,2 | 487,2 | 270,3 | 121,8 | 67,9 |
| Fallecidos | 33,1 | 21,1 | 11,8 | 7,2 | 5,0 |

Con 30 % o más, el pico queda casi en el nivel de los 45 infectados iniciales: la ola prácticamente no crece. El caso 0 % reproduce la línea base (198,6 frente a 199,3).

## 7. Propuesta de mejora

1. **Restringir temprano.** Activar una reducción de movilidad del 50 % cuando el promedio de 7 días llegue a unos 640 casos diarios (10 de junio de 2020 en esta ola). En el modelo redujo el pico un 32,5 %, los contagios un 28,6 % y los fallecidos un 22,2 %.
2. **No esperar a la mitad de la ola.** Con la misma medida a unos 1.250 casos diarios no se demostró beneficio en pico, contagios ni fallecidos.
3. **Priorizar la inmunización cuando exista vacuna.** Con 20 % de inmunes el pico bajó un 68,4 % y los fallecidos un 61,7 %. El barrido sugiere que alrededor del 30 % basta para frenar el crecimiento dentro de este modelo.

Estos porcentajes comparan escenarios dentro del modelo. No son pronósticos sobre la población real.

## 8. Limitaciones y trabajo futuro

- La validación compara curvas normalizadas y el modelo ubica el pico unos 7 días tarde.
- Los contagios confirmados dependen de la cantidad de pruebas y de la forma de reporte.
- Solo `prob-contagio` tiene un barrido de calibración guardado en el repositorio; movilidad e infectados iniciales se ajustaron sin ese registro.
- Las réplicas de cada escenario no comparten semillas. El día 9, antes de cualquier cuarentena, E2 y la base ya diferían por azar (64,0 frente a 55,5 infectados, p = 0,007). Esto afecta sobre todo a la conclusión sobre E2.
- La vacunación es hipotética: en 2020 no había vacuna disponible y se supuso 100 % de eficacia.
- No hay departamentos, edades, hogares ni cambios de conducta.

**Mejoras futuras:** usar las mismas semillas en todos los escenarios, separar por departamento, añadir un periodo de incubación (modelo SEIR) y modelar vacunación gradual con eficacia parcial.

## 9. Conclusiones

El modelo basado en agentes reproduce la forma de la primera ola de COVID-19 en Bolivia con un error de validación de 7,9 % de la altura del pico, aunque falla en la fecha del pico (lo sitúa una semana después). En los experimentos, el momento de la intervención fue decisivo: la cuarentena temprana redujo el pico en un tercio, mientras que la tardía no mostró un efecto significativo. La inmunidad previa fue la medida de mayor impacto, con la salvedad de que es un escenario hipotético para 2020.

## 10. Cómo reproducir los resultados

1. Ejecutar `pip install -r requirements.txt`.
2. Ejecutar `python preparar_datos.py`.
3. Abrir `modelo/covid_bolivia.nlogox` en NetLogo 7.0.4 y correr los experimentos de BehaviorSpace (formato Table) en `resultados/`.
4. Ejecutar `python validacion.py` y `python escenarios.py`.
