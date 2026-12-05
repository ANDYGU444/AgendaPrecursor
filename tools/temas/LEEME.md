# Herramienta de temas

Genera los temas de color de `index.html` a partir de `paletas.json`.
Solo necesita Python 3 (sin instalar nada más).

## Añadir una paleta nueva

1. Abre `tools/temas/paletas.json` y copia una de las paletas existentes al final de la lista.
2. Cambia sus valores:

   | Campo | Para qué sirve |
   |---|---|
   | `id` | Nombre interno, en minúsculas y sin espacios (ejemplo: `oceano`). No puede ser `azul`. |
   | `nombre` | Nombre que se ve en Configuración → Personalización. |
   | `modo` | `"claro"` u `"oscuro"`. Ajusta los controles del navegador (campos, barras de desplazamiento). |
   | `fondo` | Fondo de la página. |
   | `tarjeta` | Fondo de las tarjetas. |
   | `borde` | Bordes y líneas. |
   | `acento1` | Color principal: botones, Ministerio, enlaces. |
   | `acento2` | Segundo color: Actividades teocráticas. |
   | `texto1` | Texto principal. |
   | `texto2` | Texto secundario. |

   Todos los colores van como `#RRGGBB`.
3. Desde la raíz del repositorio ejecuta:

   ```
   python3 tools/temas/generar_temas.py
   ```
4. Si todo está bien, `index.html` queda actualizado. Si el contraste de algún texto es bajo, el script lo avisa y no escribe nada. Para solo revisar sin escribir, usa `--solo-verificar`.
5. Antes de publicar, sube el número `VERSION` en `sw.js` y la versión que aparece en «Acerca de» dentro de `index.html`. Así los dispositivos renuevan su copia guardada.

## Cómo funciona

- Cada paleta se convierte en un bloque `:root[data-palette="id"]` que redefine las variables de color de la aplicación.
- El script reemplaza solo lo que está entre los marcadores `TEMAS:...` de `index.html`. No edites a mano lo que hay dentro de esos marcadores, porque se sobrescribe en la siguiente ejecución.
- El tema **Azul JW** (predeterminado) no sale de este archivo: está en el CSS base de `index.html`.
- La elección del usuario se guarda en el dispositivo con la clave `registro-horas-theme`.
