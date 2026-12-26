"""Despliega el portafolio en el servidor: `git pull` en /root/portafoliomi + status.

Uso:
    SRV_PASS=... python tools/deploy_server.py

Credenciales por variable de entorno (nunca en el codigo):
    SRV_HOST  (por defecto 192.168.1.7)   SRV_PORT (por defecto 8082)
    SRV_USER  (por defecto root)          SRV_PASS  (obligatoria)

Que hace y que NO hace:
    - Solo ejecuta `git pull --ff-only origin main` dentro del repo del servidor. Si el pull
      falla (commits locales, archivo modificado a mano) lo reporta y NO fuerza nada.
    - Despues consulta /root/sites/status.sh (solo lectura) para saber si el sitio es visible.
    - Nunca ejecuta /root/sites/start.sh ni restart-tunnel.sh: eso lo decide el usuario o el
      watchdog del servidor.

Codigos de salida:
    0  despliegue OK y servicios OK
    3  despliegue OK pero hay servicios caidos (la verificacion publica puede fallar)
    1  fallo al desplegar
    2  el servidor no responde por SSH (dos intentos)
"""

import os
import sys
import time

import paramiko

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HOST = os.environ.get("SRV_HOST", "192.168.1.7")
PORT = int(os.environ.get("SRV_PORT", "8082"))
USER = os.environ.get("SRV_USER", "root")
PASS = os.environ.get("SRV_PASS")
REPO = "/root/portafoliomi"

EXIT_OK, EXIT_DEPLOY, EXIT_SSH, EXIT_DOWN = 0, 1, 2, 3


def connect():
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect(HOST, port=PORT, username=USER, password=PASS, timeout=30, banner_timeout=90)
    return cli


def run(cli, cmd, timeout=120):
    _, out, err = cli.exec_command(cmd, timeout=timeout)
    code = out.channel.recv_exit_status()
    return code, out.read().decode("utf-8", "replace"), err.read().decode("utf-8", "replace")


def main():
    if not PASS:
        print("Falta SRV_PASS en el entorno.")
        return EXIT_DEPLOY

    cli = None
    for attempt in (1, 2):
        try:
            cli = connect()
            break
        except Exception as exc:  # noqa: BLE001 - se reporta tal cual al usuario
            print(f"[SSH] intento {attempt}: {type(exc).__name__}: {exc}")
            if attempt == 1:
                time.sleep(30)
    if cli is None:
        print(f"No se pudo conectar a {HOST}:{PORT} tras 2 intentos. Nada se desplego.")
        return EXIT_SSH

    try:
        code, out, err = run(cli, f"cd {REPO} && git pull --ff-only origin main 2>&1 && git log --oneline -1")
        print(out.strip())
        if err.strip():
            print("[stderr]", err.strip())
        if code != 0:
            print("El pull fallo: no se cambio nada a mano. Revisar el repo del servidor.")
            return EXIT_DEPLOY

        code, out, _ = run(cli, "/root/sites/status.sh", timeout=180)
        lines = out.strip().splitlines()
        print("--- status.sh (ultimas lineas) ---")
        print("\n".join(lines[-12:]))
        if "RESULTADO: TODO OK" in out:
            print("DESPLIEGUE OK · servicios OK")
            return EXIT_OK
        print("DESPLIEGUE OK pero hay servicios caidos: no se reinicia nada desde aqui.")
        return EXIT_DOWN
    finally:
        cli.close()


if __name__ == "__main__":
    sys.exit(main())
