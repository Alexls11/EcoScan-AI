"""Windows desktop entry point. Keep GUI imports separate from the ML worker."""
import ctypes
import json
import logging
import os
import sys
from pathlib import Path
from threading import Thread, Event
import traceback

from http.client import HTTPConnection

BASE = Path(__file__).resolve().parent
QUIET = '--test-local' in sys.argv
HOME = Path(os.environ['LOCALAPPDATA']) / ('EcoScanAI_Test' if QUIET else 'EcoScanAI')
STATE = HOME / 'port.txt'


def diagnostic(exc):
    # No file names from requests, absolute paths, exception text or input data.
    frames = [(Path(f.filename).name, f.lineno, f.name) for f in traceback.extract_tb(exc.__traceback__)]
    logging.error('%s %s', type(exc).__name__, frames)


def alert(message):
    if not QUIET:
        ctypes.windll.user32.MessageBoxW(None, message, 'EcoScan AI', 0x10)


def ready(port):
    conn = HTTPConnection('127.0.0.1', port, timeout=4)
    try:
        conn.request('GET', '/api/status')
        response = conn.getresponse()
        return response.status == 200 and len(json.loads(response.read())['classes']) == 23
    finally:
        conn.close()


def browse(port):
    if not QUIET:
        os.startfile(f'http://127.0.0.1:{port}/')


def serve(started):
    try:
        from app import Engine, ROOT, create_app
        from werkzeug.serving import make_server
        engine = Engine(ROOT/'models')
        engine.initialize()
        stop = Event()
        logging.getLogger('werkzeug').disabled = True
        with make_server('127.0.0.1', 0, create_app(engine, stop), threaded=True) as server:
            port = server.server_port
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                if not ready(port):
                    raise RuntimeError('Inicio incompleto')
                STATE.write_text(str(port), 'ascii')
                browse(port)
                started.set()
                stop.wait()
            finally:
                server.shutdown()
                worker.join()
                with engine.lock:
                    STATE.unlink(missing_ok=True)
    except BaseException as exc:
        diagnostic(exc)
        started.set()
        alert('No se pudo iniciar EcoScan AI. Comprueba el navegador y reinstala la aplicación si el problema continúa.\nRegistro en %LOCALAPPDATA%\\EcoScanAI\\inicio.log')


def main():
    try:
        HOME.mkdir(parents=True, exist_ok=True)
        os.environ['KERAS_HOME'] = str(HOME/'keras')
        os.environ['ENABLE_RUNTIME_UPTIME_TELEMETRY'] = '0'
        logging.basicConfig(filename=HOME/'inicio.log', format='%(asctime)s %(message)s', level=logging.ERROR)
        kernel = ctypes.windll.kernel32
        kernel.CreateMutexW.restype = ctypes.c_void_p
        mutex = kernel.CreateMutexW(None, False, r'Local\EcoScanAI_10' + ('_Test' if QUIET else ''))
        if not mutex:
            raise OSError()
        if kernel.GetLastError() == 183:
            try:
                port = int(STATE.read_text('ascii'))
                if ready(port):
                    browse(port)
                    return
            except Exception:
                pass
            alert('EcoScan AI ya se está iniciando. Espera a que se abra el navegador.')
            return
        STATE.unlink(missing_ok=True)
        import tkinter as tk
        from tkinter import ttk
        splash = tk.Tk()
        splash.withdraw()
        splash.overrideredirect(True)
        splash.configure(bg='white', highlightbackground='#b4ddcd', highlightthickness=1)
        splash.geometry(f'390x215+{(splash.winfo_screenwidth()-390)//2}+{(splash.winfo_screenheight()-215)//2}')
        logo = tk.PhotoImage(file=str(BASE/'static/logo.png'))
        tk.Label(splash, image=logo, bg='white').pack(pady=(24,6))
        tk.Label(splash, text='EcoScan AI', font=('Segoe UI',18,'bold'), fg='#064e40',bg='white').pack()
        tk.Label(splash, text='Verificando modelos y preparando la CPU…',bg='white', fg='#445f57').pack(pady=6)
        progress = ttk.Progressbar(splash, length=270, mode='indeterminate')
        progress.pack(pady=6)
        progress.start(12)
        splash.deiconify()
        splash.lift()
        started = Event()
        worker = Thread(target=serve, args=(started,))
        worker.start()
        def check():
            if started.is_set():
                progress.stop()
                splash.destroy()
            else:
                splash.after(100, check)
        check()
        splash.mainloop()
        worker.join()
    except Exception as exc:
        diagnostic(exc)
        alert('No se pudo abrir EcoScan AI. Comprueba los permisos de tu carpeta de usuario y la instalación.')


if __name__ == '__main__':
    main()

