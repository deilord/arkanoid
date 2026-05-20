# Arkanoid

Clon de Arkanoid / Breakout hecho en Python con pygame. Mismo estilo visual que [tetris](https://github.com/deilord/tetris): fondo con gradiente, ladrillos con biselado 3D, paleta con glow y panel lateral con stats.

## Requisitos

- Python 3.8+
- pygame 2.5+

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecutar

```bash
python arkanoid.py
```

## Controles

- `←` / `→` o `A` / `D` mover paleta
- `Espacio` lanzar la pelota
- `P` pausa
- `R` reiniciar partida
- `Enter` siguiente nivel (tras "LEVEL CLEAR") o reiniciar (tras "GAME OVER")
- `Esc` salir

## Puntuación

Los puntos por ladrillo se multiplican por el nivel actual.

| Fila | Color    | Puntos base |
|------|----------|-------------|
| 1    | Rojo     | 50          |
| 2    | Naranja  | 40          |
| 3    | Amarillo | 30          |
| 4    | Verde    | 20          |
| 5    | Azul     | 10          |

Cada nivel completado aumenta la velocidad de la pelota (~12% por nivel).
