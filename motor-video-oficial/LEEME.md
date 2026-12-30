# Motor del video oficial 1 de ValueCode

Código con el que se armó el primer video (vertical 1080×1920, 30 fps, 2:57).

| Archivo | Qué hace |
|---|---|
| `main.js` | Las 55 escenas, los subtítulos y las notas de fuente |
| `eng.js` | Vidrio (glassmorphism), marcos de video, barras y textos de cristal |
| `t3.js`, `cmat.js` | Objetos 3D: celular, barco, barriles, monedas, metales, globo |
| `cri.js`, `crit.js` | Formas fluidas de colores (bucles de 8 segundos) |
| `limpiar_voz.py`, `mix2.py` | Limpieza de la voz y mezcla con música y efectos |
| `data.json` | Series de datos usadas en los gráficos |

Estilo: fondo negro, fuente Inter, formas de cristal multicolor en movimiento y vidrio solo en tarjetas, etiquetas y la pantalla del celular.

No se incluyen las librerías (three, d3-geo, topojson-client), la fuente Inter, los bucles ya renderizados ni los cuadros de los videos: se vuelven a generar o descargar.
