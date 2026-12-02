# Documento técnico - Software Método Gráfico (PL)

## 1. Arquitectura
Proyecto organizado por módulos:

- `main.py`: punto de entrada.
- `app/modelo.py`: estructuras de datos (`ModeloPL`, `Restriccion`), formato y validación básica.
- `app/solver.py`: motor matemático del método gráfico.
- `app/ui.py`: interfaz gráfica Tkinter + visualización Matplotlib embebida.
- `tests/resultados_casos.json`: salida de banco de pruebas ejecutado.

## 2. Modelo de datos
- **Función objetivo**: `tipo in {max,min}`, `Z = c1*x + c2*y`.
- **Restricción**: `a*x + b*y {<=,>=,=} c`, con nombre opcional.
- **Condiciones de signo**: `x>=0`, `y>=0` como restricciones adicionales.

## 3. Algoritmo (según especificación)
1. **Leer modelo**: objetivo, restricciones y condiciones de signo.
2. **Construir rectas límite**: cada restricción se trata como igualdad `a*x+b*y=c` para intersecciones.
3. **Calcular intersecciones**:
   - Entre pares de rectas: solución del sistema 2x2 por determinante.
   - Con ejes: se incluyen al agregar `x>=0`, `y>=0` como restricciones.
4. **Filtrar puntos factibles**: cada punto candidato se verifica contra **todas** las restricciones (incluyendo signo).
5. **Construir región factible**: intersección de semiplanos; en gráfica se sombrea la máscara factible.
6. **Identificar y ordenar vértices**: deduplicación por tolerancia y orden angular alrededor del centroide.
7. **Evaluar función objetivo**: calcula `Z=c1*x+c2*y` en cada vértice factible.
8. **Determinar resultado**:
   - Óptimo único / múltiples: compara Z con tolerancia.
   - No factible: sin vértices/puntos factibles.
   - No acotado: existe dirección factible ilimitada que mejora Z.
   - Región no acotada con óptimo finito: no acotado en región, pero sin dirección de mejora.
9. **Presentar**: gráfica, tabla de vértices, óptimo, restricciones activas y explicación.

## 4. Validaciones
- Coeficientes numéricos en objetivo y restricciones.
- Rechazo de restricciones inválidas `0x+0y signo c` inconsistentes/triviales.
- Verificación de factibilidad por todas las restricciones.
- Tolerancias numéricas (`1e-8/1e-7`) para comparaciones flotantes.
- Detección de redundancia por muestreo/factibilidad relativa (restricción que no altera la región).

## 5. Representación gráfica
- Plano cartesiano con ejes y grilla.
- Rectas de restricciones con etiqueta.
- Sombreado suave de semiplanos y sombreado fuerte de región factible.
- Vértices con coordenadas.
- Óptimo marcado con estrella roja.
- Recta de isoutilidad/objetivo en Z óptimo (línea punteada roja).
- Actualización automática al modificar el modelo.

## 6. Complejidad
Con `m` restricciones (incluyendo no negatividad), la enumeración de intersecciones es O(m^2); la verificación de factibilidad sobre candidatos es O(m^3) en peor caso simple, suficiente para problemas gráficos 2D.

## 7. Limitaciones conocidas
- Diseñado para 2 variables de decisión (método gráfico).
- La detección de redundancia y acotamiento usa heurísticas geométricas/muestreo robustas para 2D; casos patológicos numéricos extremos pueden requerir ajuste de tolerancia.
- No implementa simplex ni variables > 2.

## 8. Estructura para extensiones
- `solver.py` puede ampliarse para exportar pasos intermedios o soporte simbólico.
- `ui.py` puede incorporar ingreso por tabla CSV o modo paso a paso.
