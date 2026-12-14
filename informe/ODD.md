## Protocolo ODD del modelo

Descripción según el protocolo ODD (Overview, Design concepts, Details) del modelo `modelo/covid_bolivia.nlogox`, hecho en NetLogo 7.0.4.

### 1. Propósito

Estimar cuánto cambian el pico de contagios, el total de infectados y los fallecidos de la primera ola de COVID-19 en Bolivia (1 de junio al 29 de agosto de 2020) si se reduce la movilidad antes o después, o si una parte de la población empieza inmune.

### 2. Entidades, variables de estado y escalas

Las entidades son **personas** (turtles) y **celdas** (patches). Las celdas solo sirven como lugar de encuentro.

| Variable | Entidad | Descripción |
|---|---|---|
| estado | Persona | S susceptible, I infectado, R recuperado, D fallecido |
| dias-infectado | Persona | Días transcurridos desde el contagio |
| vacunado? | Persona | Verdadero si empezó inmune (escenario E3) |
| posición y rumbo | Persona | Ubicación continua en el mundo |
| cuarentena? | Global | Indica si la restricción de movilidad está activa |
| casos-nuevos, casos-acumulados | Global | Contagios del día y desde el inicio |

**Escalas:** 1 tick = 1 día y cada corrida dura 90 días. El mundo es de 53 x 53 celdas y sus bordes se conectan entre sí. Hay 3.000 agentes (cerca de 1,07 por celda). Para comparar en magnitud, 1 caso simulado equivale a 121 casos reales. Ese factor se ajustó a los datos: los agentes no representan a toda la población de Bolivia.

### 3. Resumen de procesos y orden de ejecución

Cada día se ejecutan, en este orden:

1. Se comprueba si la cuarentena está activa.
2. Cada persona viva se mueve (submodelo *Movimiento*).
3. Cada infectado avanza su enfermedad (submodelo *Enfermedad*).
4. Los susceptibles se contagian (submodelo *Contagio*). Todos se evalúan con la misma situación de ese día.
5. Se actualizan colores, contadores y gráficos.

### 4. Conceptos de diseño

- **Principios básicos:** epidemia tipo SIRD representada con agentes. La transmisión depende de la coincidencia en el espacio.
- **Emergencia:** la forma de la curva, la altura y el día del pico surgen de los movimientos y contagios individuales. No están programados.
- **Adaptación, objetivos, aprendizaje y predicción:** los agentes no toman decisiones ni aprenden. La cuarentena se impone desde fuera en un día fijado.
- **Percepción:** cada susceptible solo considera a los infectados de su celda.
- **Interacción:** directa y local, mediante el contagio dentro de una celda.
- **Estocasticidad:** son aleatorios las posiciones iniciales, la dirección de cada paso, quién se queda quieto en cuarentena, cada contagio, cada muerte, la antigüedad de la infección inicial y quiénes empiezan vacunados.
- **Colectivos:** no hay familias, barrios ni departamentos.
- **Observación:** BehaviorSpace registra en cada día casos nuevos, infectados, recuperados, susceptibles, vacunados y fallecidos, con 30 réplicas por escenario.

### 5. Inicialización

Se crean 3.000 personas en posiciones aleatorias, todas susceptibles. Se eligen 45 al azar como infectadas, con una antigüedad de infección aleatoria entre 0 y 13 días. En E3 se marca además como inmune el 20 % de los susceptibles.

### 6. Datos de entrada

`datos/casos_reales.csv` (casos diarios suavizados) se usa para dibujar la curva real y para validar. No modifica la dinámica de la simulación.

### 7. Submodelos

**Movimiento.** La persona gira a un ángulo al azar y avanza `movilidad` = 1,5 celdas. Con cuarentena activa se queda quieta con probabilidad `reduccion-movilidad` = 50 %.

**Enfermedad.** El infectado suma un día. Al llegar a `duracion-infeccion` = 14 días fallece con probabilidad `letalidad` = 4,39 %; si no, se recupera y no vuelve a infectarse.

**Contagio.** Un susceptible que comparte celda con k infectados se contagia con probabilidad

**P(contagio) = 1 − (1 − p)^k**, con p = `prob-contagio` = 0,10.

**Referencia en ecuaciones diferenciales (SIR).** El mismo sistema, suponiendo que todos se mezclan con todos, se escribe como:

- dS/dt = −β S I / N
- dI/dt = β S I / N − γ I
- dR/dt = γ I

donde β es la tasa de transmisión y γ = 1/14 por día. El modelo de agentes reemplaza la mezcla homogénea por contactos locales, lo que permite probar cambios de movilidad de forma directa.
