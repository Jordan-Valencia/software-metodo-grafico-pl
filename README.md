# Software Método Gráfico - Programación Lineal

Aplicación de escritorio en **Python (Tkinter + Matplotlib)** para resolver problemas de Programación Lineal con **dos variables** mediante el método gráfico.

## Características
- Ingreso de función objetivo (**Maximizar/Minimizar**) y coeficientes `c1, c2`.
- Restricciones dinámicas con signos `<=`, `>=`, `=`.
- Condiciones de signo `x >= 0`, `y >= 0`.
- Cálculo automático de intersecciones, vértices factibles, evaluación de `Z` y solución óptima.
- Detección de casos especiales:
  - Óptimo único
  - Óptimos múltiples
  - No factible
  - No acotado
  - Región no acotada con óptimo finito
  - Restricciones redundantes
- **UI mejorada**: diseño oscuro/moderno, badges de estado, resumen visual, animación al graficar (región factible → rectas → vértices → óptimo), pulso del punto óptimo y resaltado de filas óptimas.
- Exportación de gráfica PNG y resumen TXT.

## Requisitos
- Python 3.10+ (recomendado 3.11/3.13)
- Windows (probado), también funciona en otros SO con Tkinter disponible.

## Instalación y ejecución
```bash
pip install -r requirements.txt
python main.py
```

## Estructura
```text
software-metodo-grafico/
  app/
    modelo.py      # Modelo y validaciones
    solver.py      # Motor matemático del método gráfico
    plotting.py    # Utilidad de gráfica
    ui.py          # Interfaz gráfica y animaciones
  docs/
    manual_usuario.md
    documento_tecnico.md
  tests/
    run_tests.py
    banco_pruebas.md
    resultados_casos.json
  main.py
  requirements.txt
```

## Pruebas
```bash
python tests/run_tests.py
```

## Entregables cubiertos
- Código fuente completo y comentado.
- Manual de usuario.
- Documento técnico.
- Banco de pruebas con casos obligatorios y adicionales.
- Software ejecutable puede generarse con PyInstaller:

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name MetodoGraficoPL main.py
```
