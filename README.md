# Simulación de COVID-19 en Bolivia con NetLogo

Trabajo final de SIS-216 (Modelado, Dinámica de Sistemas y Simulación). Modelo basado en agentes de la primera ola (1 de junio a 29 de agosto de 2020), validado con datos reales y usado para comparar tres intervenciones.

## Resultados principales (30 réplicas por escenario)

| Escenario | Pico de infectados frente a la base |
|---|---|
| E1 Cuarentena temprana (día 10) | −32,5 % |
| E2 Cuarentena tardía (día 40) | −10,3 % (no significativo) |
| E3 20 % inmune al inicio | −68,4 % |

Validación: NRMSE de 0,079 en los días 64 a 90; el día del pico simulado es 56 y el real 49.

## Contenido

| Carpeta o archivo | Qué contiene |
|---|---|
| `datos/` | Series originales y `casos_reales.csv` |
| `modelo/` | Modelo NetLogo y sus notas |
| `resultados/` | Salidas de BehaviorSpace y métricas |
| `graficas/` | Figuras de validación y escenarios |
| `informe/` | [Informe PDF](informe/InformeModelado.pdf), [protocolo ODD](informe/ODD.md) y texto del informe |
| `presentacion/` | [Presentación en PowerPoint](presentacion/Presentacion_COVID19_Bolivia.pptx) |
| `preparar_datos.py`, `validacion.py`, `escenarios.py` | Preparación y análisis |

## Cómo ejecutarlo

1. Abrir `modelo/covid_bolivia.nlogox` con NetLogo 7.0.4, elegir un escenario, pulsar `setup` y `go`.
2. Para repetir el análisis, desde la raíz:

```
pip install -r requirements.txt
python preparar_datos.py
python validacion.py
python escenarios.py
```

Fuente de datos: [mauforonda/covid19-bolivia](https://github.com/mauforonda/covid19-bolivia).

## Integrantes (Grupo F)

- Coaquira Uriarte Ian Jamid
- Nina Rojas Josue Emmanuel
- Lopez Botelo Mauricio Enrique
