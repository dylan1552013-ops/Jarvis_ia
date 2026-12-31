import datetime
import platform
import subprocess
from ddgs import DDGS

def obtener_fecha_y_hora() -> str:
    """Devuelve la fecha y la hora actual del sistema."""
    ahora = datetime.datetime.now()
    return ahora.strftime("Hoy es %d/%m/%Y y son las %H:%M.")

def abrir_aplicacion(nombre_app: str) -> str:
    """
    Abre una aplicación permitida en el sistema operativo.
    Opciones válidas: 'calculadora', 'bloc_notas', 'navegador'.
    """
    sistema = platform.system()
    app = nombre_app.lower().strip()

    try:
        if sistema == "Windows":
            comandos = {
                "calculadora": "calc.exe",
                "bloc_notas": "notepad.exe",
                "navegador": "start msedge",
            }
            if app in comandos:
                subprocess.Popen(comandos[app], shell=True)
                return f"Abriendo {app}."
        return f"La aplicación '{nombre_app}' no está en la lista permitida."
    except Exception as e:
        return f"No se pudo abrir la aplicación: {e}"

def buscar_en_la_web(consulta: str, max_resultados: int = 5) -> str:
    """Busca información actualizada en internet y devuelve títulos, resúmenes y enlaces."""
    consulta = (consulta or "").strip()
    if not consulta:
        return "La consulta está vacía."

    max_resultados = max(1, min(int(max_resultados), 8))
    lineas = []

    try:
        with DDGS() as ddgs:
            resultados = list(ddgs.text(consulta, max_results=max_resultados))
    except Exception as e:
        return f"Error al consultar la web: {e}"

    if not resultados:
        return "No se encontraron resultados."

    for i, item in enumerate(resultados, start=1):
        if isinstance(item, str):
            lineas.append(f"[{i}] {item.strip()}")
            continue
        if not isinstance(item, dict):
            continue

        titulo = (item.get("title") or "Sin título").strip()
        cuerpo = (item.get("body") or "").strip()
        enlace = (item.get("href") or "").strip()
        lineas.append(f"[{i}] {titulo}\n    Resumen: {cuerpo}\n    Fuente: {enlace}")

    return "\n".join(lineas) if lineas else "No se encontraron resultados útiles."