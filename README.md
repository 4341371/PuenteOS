# puenteOS

El sistema operativo de Mortadelo Sins. Universal (Windows, Linux, macOS). Donde todo explota, pero funciona (a veces).

## Requisitos

- Python 3.11+
- pip

## Instalación

```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

En Windows, activa el entorno con `.venv\\Scripts\\activate` antes de instalar las dependencias y ejecutar la aplicación. Asegúrate de ejecutar `python main.py` desde el mismo terminal donde activaste el entorno.

## Atajos

| Atajo | Acción |
|---|---|
| Ctrl+Escape | Alternar Inicio |
| Ctrl+Alt+Delete | BSOD paródico |
| Ctrl+Shift+E | Explorador |
| Ctrl+Shift+T | Terminal |
| Ctrl+Shift+Escape | Administrador de tareas |
| Ctrl+Shift+N | Navegador del sistema |
| Ctrl+Q | Buscar en Inicio |
| Meta+R | Ejecutar app puenteOS |
| Alt+Tab | Selector de ventanas |
| Alt+` | Cascada de ventanas |
| Alt+F4 | Cerrar puenteOS |
| F11 | Alternar fullscreen |
| Escape | Cerrar panel activo |
| Ctrl+Shift+L | Pantalla de bloqueo |
| Ctrl+Shift+P | Animación de apagado |

## Funciones añadidas

- **Ventanas Aero:** se alojan dentro del escritorio fullscreen (no muestran el host al moverlas); ajustar a mitades/esquinas, vista previa de zona, sacudir para minimizar las demás, cascada, selector visual y restauración de geometría.
- **Barra:** miniaturas al pasar el puntero, Jump Lists con recientes y tareas, grupos con contador, Aero Peek y menú de propiedades.
- **Explorador:** bibliotecas rápidas y carpetas fijadas, ruta editable, historial atrás/adelante, búsqueda en vivo, vistas de iconos/detalles, vista previa, propiedades, ZIP y papelera recuperable. Supr mueve a la papelera; no hay borrado permanente.
- **Herramientas:** Administrador de tareas de solo lectura y Panel de control con acciones para volúmenes de solo lectura, identidad de red, servicios ficticios, sonido, perfiles, temas, accesibilidad y copias restaurables de preferencias. Incluye Recortes, lupa, teclado virtual, mapa de caracteres y notas adhesivas persistentes. Las operaciones de seguridad, red y mantenimiento son simuladas; nunca cambian servicios, firewall, cuentas o discos reales.

La terminal es una shell real solicitada por el proyecto; las funciones simuladas no ejecutan apagado, reinicio, kill ni cambios administrativos en el equipo.

La terminal ofrece comandos comunes con nombres de CMD y Linux: `help`/`ayuda`, `cls`/`clear`, `dir`/`ls`, `type`/`cat`, `cd`, `pwd`, `mkdir`/`md`, `echo`, `whoami`, `date`, `time`, `history` y `exit`. Los demás comandos se envían al shell nativo disponible. Para mantener la interfaz fluida, la salida visible se limita a 3000 líneas y las lecturas `type`/`cat` a 256 KB.

## Apagado

**Apagar** solo cierra la app. Tu PC sigue encendido. Mortadelo no tiene permiso para apagar tu PC; la TIA lo prohíbe.

La pantalla de apagado muestra la fotografía local `foto.png` a pantalla completa como fondo; conserva la foto completa centrada y rellena el resto de la pantalla con una versión atenuada para no recortar a los agentes.

## Licencia

MIT, o Licencia de la TIA: no copiar, no pegar, no hacer nada.

## Empaquetado

```bash
pyinstaller --windowed --onefile main.py
```
