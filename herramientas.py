import datetime
import platform
import subprocess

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

from ddgs import DDGS


def buscar_en_la_web(consulta: str, max_resultados: int = 5) -> str:
    """Busca información reciente en la web y devuelve un resumen con fuentes."""
    consulta = (consulta or "").strip()
    if not consulta:
        return "Consulta vacía."

    resultados = []
    with DDGS() as ddgs:
        for item in ddgs.text(consulta, max_results=max_resultados):
            titulo = item.get("title", "Sin título")
            enlace = item.get("href", "")
            cuerpo = item.get("body", "")
            resultados.append(f"- {titulo}\n  {cuerpo}\n  Fuente: {enlace}")

    if not resultados:
        return "No se encontraron resultados recientes."

    return "\n".join(resultados)