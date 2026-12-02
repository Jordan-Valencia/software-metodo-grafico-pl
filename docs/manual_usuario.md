# Manual de usuario - Software Método Gráfico (PL)

## 1. Requisitos
- Windows 10/11
- Python 3.10+ instalado
- Dependencias: `numpy`, `matplotlib` (Tkinter viene con Python estándar en Windows)

Instalación de dependencias:
```bash
pip install numpy matplotlib
```

## 2. Ejecución
Desde la carpeta `software-metodo-grafico`:
```bash
python main.py
```

## 3. Ingreso del modelo
1. **Función objetivo**: seleccione *Maximizar* o *Minimizar* e ingrese coeficientes `c1` y `c2` para `Z = c1*x + c2*y`.
2. **Restricciones**: use *Agregar restricción* e ingrese `a`, `b`, signo (`<=`, `>=`, `=`) y `c` para `a*x + b*y signo c`.
3. **Condiciones de signo**: active/desactive `x >= 0` y `y >= 0`.
4. Presione **Resolver modelo**. La gráfica y resultados se actualizan automáticamente al editar.

## 4. Botones principales
- **Agregar restricción / Eliminar última**: administra restricciones.
- **Resolver modelo**: ejecuta el método gráfico.
- **Limpiar modelo**: reinicia la interfaz.
- **Cargar ejemplo**: carga el ejemplo del enunciado.
- **Exportar gráfica PNG**: guarda la gráfica.
- **Exportar resumen TXT**: guarda el reporte de resultados.

## 5. Lectura de resultados
- **Estado**: óptimo único, óptimos múltiples, no factible, no acotado o error.
- **Vértices evaluados**: tabla con punto `(x,y)`, valor `Z` y restricciones activas.
- **Óptimo**: marcado con estrella roja en la gráfica y recta `Z` en el valor óptimo.
- **Restricciones activas**: las que se cumplen como igualdad en el óptimo.
- **Restricciones redundantes**: no cambian la región factible.
- **Región acotada**: indica si la región está limitada; se distingue de no acotado.

## 6. Casos especiales que detecta
- Solución óptima única.
- Soluciones óptimas múltiples (arista óptima).
- Problema no factible.
- Problema no acotado.
- Región factible no acotada con óptimo finito.
- Restricciones redundantes.

## 7. Nota para sustentación
Durante la sustentación se pueden cambiar coeficientes/restricciones y presionar **Resolver modelo** para recalcular en tiempo real. El software muestra vértices, factibilidad, evaluación de Z y justificación del estado.
