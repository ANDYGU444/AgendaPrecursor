# Registro de Horas (aplicación instalable)

Contenido de esta carpeta:

- `index.html`: la aplicación completa.
- `manifest.webmanifest`: nombre, colores e iconos de la aplicación.
- `sw.js`: permite usarla sin conexión.
- `icons/`: iconos generados a partir del logo.

## Importante

Un navegador solo permite instalar una aplicación web si se abre desde una dirección `https://`.
Abrir `index.html` directamente desde el celular o la computadora NO permite instalarla.
Por eso hay que subir la carpeta completa a un hosting gratuito.

## Opción A: GitHub Pages

1. Crea un repositorio nuevo (por ejemplo `registro-horas`).
2. Sube TODO el contenido de esta carpeta a la raíz del repositorio (con la carpeta `icons`).
3. Ve a Settings → Pages → Branch: `main` / carpeta `/ (root)` → Save.
4. Espera un minuto y abre `https://TU-USUARIO.github.io/registro-horas/`.

## Opción B: Netlify (la más rápida)

1. Entra a https://app.netlify.com/drop
2. Arrastra esta carpeta completa.
3. Netlify te da una dirección https lista para usar.

## Cómo instalarla

- Android (Chrome o Edge): abre la dirección, pulsa «Instalar» en el aviso de la página, o el menú ⋮ → «Instalar aplicación».
- iPhone o iPad (solo Safari): botón Compartir → «Añadir a pantalla de inicio».
- Computadora (Chrome o Edge): icono de instalar en la barra de direcciones.

## Datos

- Todo se guarda en el dispositivo (localStorage). No se envía nada a ningún servidor.
- En iPhone, la aplicación instalada guarda sus datos aparte de Safari. Si ya registraste horas, usa «Copiar mis datos» en Configuración antes de instalar y «Restaurar» después, dentro de la aplicación.
- Cada dispositivo tiene sus propios datos. Para pasarlos de uno a otro, usa la copia de seguridad.

## Publicar una actualización

Si cambias algo en `index.html`, cambia también el número `VERSION` al inicio de `sw.js` (por ejemplo de `1.0.0` a `1.0.1`).
Así los dispositivos renuevan su copia guardada. La versión nueva se ve la segunda vez que se abre la aplicación.

Hecho por RF · https://andygu444.github.io/rfcreativestudio/

## Temas de color

En Configuración → Personalización se puede cambiar el tema de la aplicación.
Las paletas se definen en `tools/temas/paletas.json` y se generan en `index.html` con
`python3 tools/temas/generar_temas.py`. Instrucciones para añadir una paleta nueva: `tools/temas/LEEME.md`.
