import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

# los sospechosos habituales, para el modo rapido
PUERTOS_COMUNES = [
    21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445,
    993, 995, 1433, 1521, 3306, 3389, 5432, 5900, 6379,
    8000, 8080, 8443, 27017,
]

SERVICIOS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 135: "MSRPC", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAPS",
    995: "POP3S", 1433: "MSSQL", 1521: "Oracle", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis",
    8000: "HTTP alt", 8080: "HTTP proxy", 8443: "HTTPS alt",
    27017: "MongoDB",
}

# puertos que si estan abiertos hacia fuera dan mal rollo
DELICADOS = {23, 135, 139, 445, 1433, 3306, 3389, 5432, 5900, 6379, 27017}


def resolver(host):
    """Devuelve la IP de un nombre de dominio. None si no resuelve."""
    try:
        return socket.gethostbyname(host)
    except socket.gaierror:
        return None


def probar_puerto(ip, puerto, timeout=1.0):
    """
    Intenta abrir una conexion TCP. Si connect_ex devuelve 0
    el puerto esta escuchando.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        return s.connect_ex((ip, puerto)) == 0
    except socket.error:
        return False
    finally:
        s.close()


def leer_banner(ip, puerto, timeout=1.0):
    """
    Muchos servicios se presentan solos al conectar. SSH y FTP
    sobre todo. A los HTTP hay que pedirselo.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((ip, puerto))

        if puerto in (80, 8000, 8080):
            s.send(b"HEAD / HTTP/1.0\r\n\r\n")

        datos = s.recv(1024).decode("utf-8", errors="ignore").strip()
        return datos.split("\n")[0][:80] if datos else None
    except (socket.error, socket.timeout):
        return None
    finally:
        s.close()


def escanear(host, puertos=None, hilos=100, timeout=1.0, con_banner=True):
    """
    Escanea una lista de puertos en paralelo.
    Devuelve (ip, lista_de_resultados). ip es None si no resuelve.
    """
    ip = resolver(host)
    if ip is None:
        return None, []

    if puertos is None:
        puertos = PUERTOS_COMUNES

    abiertos = []

    with ThreadPoolExecutor(max_workers=hilos) as pool:
        tareas = {pool.submit(probar_puerto, ip, p, timeout): p for p in puertos}

        for tarea in as_completed(tareas):
            puerto = tareas[tarea]
            if tarea.result():
                abiertos.append(puerto)

    abiertos.sort()

    resultados = []
    for p in abiertos:
        resultados.append({
            "puerto": p,
            "servicio": SERVICIOS.get(p, "desconocido"),
            "banner": leer_banner(ip, p, timeout) if con_banner else None,
            "delicado": p in DELICADOS,
        })

    return ip, resultados


def rango(texto):
    """
    Convierte '80', '1-100' o '22,80,443' en una lista de puertos.
    """
    puertos = set()

    for trozo in texto.split(","):
        trozo = trozo.strip()
        if "-" in trozo:
            ini, fin = trozo.split("-")
            puertos.update(range(int(ini), int(fin) + 1))
        else:
            puertos.add(int(trozo))

    return sorted(p for p in puertos if 1 <= p <= 65535)
