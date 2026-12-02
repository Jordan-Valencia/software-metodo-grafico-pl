# Banco de pruebas - Método Gráfico PL

Incluye los 5 escenarios obligatorios y casos adicionales (redundante, óptimo fuera de ejes, región no acotada con óptimo finito).

| # | Caso | Modelo | Esperado | Obtenido | Estado |
|---|------|--------|----------|----------|--------|
| 1 | 1. Maximización acotada única | `Max Z=40x+30y; 2x+y<=40; x+2y<=50; x<=15; x,y>=0` | Óptimo único (10,20), Z=1000 | optimo_unico; opt=(10,20) Z=1000; Z=1000.0; redundantes=-; acotada=True | OK |
| 2 | 2. Minimización acotada | `Min Z=3x+2y; x+y>=4; x>=1; y>=1; x<=5; y<=5; x,y>=0` | Óptimo único (1,3), Z=9 | optimo_unico; opt=(1,3) Z=9; Z=9.0; redundantes=x >= 0, y >= 0; acotada=True | OK |
| 3 | 3. Óptimos múltiples | `Max Z=2x+4y; x+2y<=8; x<=6; y<=4; x,y>=0` | Óptimos múltiples, Z=16 en (0,4) y (6,1) | optimos_multiples; opt=(6,1) Z=16; (0,4) Z=16; Z=16.0; redundantes=R3; acotada=True | OK |
| 4 | 4. No factible | `Max Z=x+y; x+y<=2; x+y>=5; x,y>=0` | No factible | no_factible; opt=-; Z=None; redundantes=-; acotada=False | OK |
| 5 | 5. Región no acotada (no acotado) | `Max Z=x+y; x-y>=1; x>=0; y>=0` | No acotado (región no acotada) | no_acotado; opt=-; Z=None; redundantes=R2, x >= 0; acotada=False | OK |
| 6 | 6. Restricciones redundantes | `Max Z=3x+5y; x<=4; y<=6; x+y<=12; 3x+2y<=18; x,y>=0` | Óptimo único (2,6), Z=36; R3 redundante | optimo_unico; opt=(2,6) Z=36; Z=36.0; redundantes=R3; acotada=True | OK |
| 7 | 7. Óptimo no en ejes | `Max Z=5x+4y; 6x+4y<=24; x+2y<=6; -x+y<=1; y<=2; x,y>=0` | Óptimo único (3,1.5), Z=21 (no en ejes) | optimo_unico; opt=(3,1.5) Z=21; Z=21.0; redundantes=-; acotada=True | OK |
| 8 | 8. Región no acotada con óptimo finito | `Min Z=2x+y; x+y>=5; x>=0; y>=0` | Región no acotada con óptimo finito (0,5), Z=5 | optimo_unico; opt=(0,5) Z=5; Z=5.0; redundantes=R2, R3, x >= 0, y >= 0; acotada=False | OK |