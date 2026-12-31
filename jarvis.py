import asyncio
import os
import subprocess
import tempfile
import time
import edge_tts
from dotenv import load_dotenv
from google import genai
from google.genai import types

from herramientas import abrir_aplicacion, obtener_fecha_y_hora
from herramientas import buscar_en_la_web

load_dotenv()
client = genai.Client()

def responder_con_busqueda(pregunta: str, modelo: str = "gemini-2.5-flash") -> str:
    config = types.GenerateContentConfig(
        system_instruction=INSTRUCCIONES,
        tools=[buscar_en_la_web],
        temperature=0.3,
    )

    for intento in range(3):
        try:
            respuesta = cliente.models.generate_content(
                model=modelo,
                contents=pregunta,
                config=config,
            )
            return (respuesta.text or "No pude generar una respuesta.").strip()
        except APIError as e:
            if getattr(e, "code", None) == 503 and intento < 2:
                time.sleep(1.5 * (intento + 1))
                continue
            raise

async def _generar_audio(texto: str, ruta_mp3: str):
    comunicador = edge_tts.Communicate(texto, voice="es-ES-AlvaroNeural")
    await comunicador.save(ruta_mp3)

def _buscar_vlc() -> str | None:
    rutas = [
        r"C:\Program Files\VideoLAN\VLC\vlc.exe",
        r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
    ]
    for ruta in rutas:
        if os.path.exists(ruta):
            return ruta
    return None


def hablar(texto: str):
    print(f"\nJARVIS: {texto}")
    limpio = (
        texto.replace("*", "")
        .replace("#", "")
        .replace("`", "")
        .replace("\n", " ")
        .strip()
    )
    if not limpio:
        return

    ruta_mp3 = os.path.abspath("respuesta_temp.mp3")

    try:
        asyncio.run(_generar_audio(limpio, ruta_mp3))
        vlc_exe = _buscar_vlc()

        if vlc_exe:
            subprocess.run(
                [
                    vlc_exe,
                    "--intf", "dummy",
                    "--dummy-quiet",
                    "--play-and-exit",
                    "--no-video",
                    ruta_mp3,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
                check=False,
            )
        else:
            ps_script = (
                "Add-Type -AssemblyName PresentationCore; "
                "$player = New-Object System.Windows.Media.MediaPlayer; "
                f"$player.Open([Uri]::new('{ruta_mp3}')); "
                "$t = 0; while (-not $player.NaturalDuration.HasTimeSpan -and $t -lt 50) {{ Start-Sleep -Milliseconds 100; $t++ }}; "
                "$player.Play(); "
                "if ($player.NaturalDuration.HasTimeSpan) {{ Start-Sleep -Milliseconds ([int]$player.NaturalDuration.TimeSpan.TotalMilliseconds + 300) }} else {{ Start-Sleep -Seconds 4 }}; "
                "$player.Stop(); $player.Close()"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
                creationflags=subprocess.CREATE_NO_WINDOW,
                check=False,
            )
    except Exception as e:
        print(f"\n[Aviso de audio]: {e}")
    finally:
        time.sleep(0.3)
        if os.path.exists(ruta_mp3):
            try:
                os.remove(ruta_mp3)
            except PermissionError:
                pass

def escuchar() -> str:
    return input("\nTú (escribe): ").strip()

instrucciones = (
    "Eres JARVIS, un asistente técnico de inteligencia artificial en español. "
    "Eres preciso, educado, ligeramente ingenioso y muy breve: tus respuestas "
    "se leerán en voz alta, así que evita listas largas o formato complejo."
)

chat = client.chats.create(
    model="gemini-3.8-flash",
    config=types.GenerateContentConfig(
        system_instruction=instrucciones,
        tools=[obtener_fecha_y_hora, abrir_aplicacion],
        temperature=0.6,
    ),
)


def iniciar_jarvis():
    hablar("Sistemas inicializados. Di 'Jarvis' seguido de tu orden.")

    while True:
        try:
            entrada = escuchar()
            if not entrada:
                continue

            texto_min = entrada.lower()

            if "jarvis" not in texto_min:
                continue

            if any(palabra in texto_min for palabra in ["apágate", "salir", "detente"]):
                hablar("Desconectando sistemas. Hasta pronto.")
                break

            orden = texto_min.replace("jarvis", "").strip()
            if not orden:
                hablar("¿Sí? Te escucho.")
                continue

            respuesta = None
            for intento in range(3):
                try:
                    respuesta = chat.send_message(orden)
                    break
                except Exception as err:
                    texto_err = str(err)
                    if "503" in texto_err or "UNAVAILABLE" in texto_err:
                        if intento < 2:
                            print(f"\n[Servidor saturado, reintentando ({intento + 1}/3)...]")
                            time.sleep(2 * (intento + 1))
                            continue
                    raise

            if respuesta is not None:
                hablar(respuesta.text or "Orden ejecutada.")
        except KeyboardInterrupt:
            hablar("Interrupción detectada. Hasta luego.")
            break
        except Exception as e:
            print(f"\n[Error en el ciclo]: {e}")
            if "503" in str(e) or "UNAVAILABLE" in str(e):
                hablar("Los servidores están con mucha demanda en este momento. Intenta de nuevo en unos segundos.")
            else:
                hablar("Ocurrió un error al procesar la solicitud.")
            time.sleep(1)


if __name__ == "__main__":
    iniciar_jarvis()