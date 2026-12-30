# Motor del video oficial 1 de ValueCode

**Este es el estándar visual y de audio de todos los videos de ValueCode** (aprobado el 30 de diciembre de 2026).

Código con el que se armó el primer video (vertical 1080×1920, 30 fps, 2:57).

| Archivo | Qué hace |
|---|---|
| `main.js` | Las 55 escenas, los subtítulos y las notas de fuente |
| `eng.js` | Vidrio (glassmorphism), marcos de video, barras y textos de cristal |
| `t3.js`, `cmat.js` | Objetos 3D: celular, barco, barriles, monedas, metales, globo |
| `cri.js`, `crit.js` | Formas fluidas de colores (bucles de 8 segundos) |
| `limpiar_voz.py` | Elige las tomas buenas y calcula los tiempos de cada palabra |
| `voz_natural.py`, `voz_color.py` | Voz final: conserva respiraciones, sin reducción de ruido ni estiramiento espectral |
| `parche_metales.py` | Reordena la frase del cobre (2:15 a 2:24) con la voz original |
| `mezcla_final.py` | Mezcla de voz, música y efectos a −13 LUFS (`mix2.py` es la primera versión) |
| `data.json` | Series de datos usadas en los gráficos |

Estilo: fondo negro, fuente Inter, formas de cristal multicolor en movimiento y vidrio solo en tarjetas, etiquetas y la pantalla del celular.

No se incluyen las librerías (three, d3-geo, topojson-client), la fuente Inter, los bucles ya renderizados ni los cuadros de los videos: se vuelven a generar o descargar.

## Reglas de la voz

- Usar siempre la grabación original, sin pasarla antes por filtros de ruido.
- No acelerarla con `rubberband`: suena robótica. Si hay que ganar tiempo, máximo 8 % con `voz_natural.py`.
- Los Reels de más de 3:00 no se recomiendan a quienes no te siguen: mantener el video por debajo de ese tiempo.
