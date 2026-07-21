# escaner-puertos

Escáner de puertos TCP con hilos. Detecta qué está escuchando en una máquina, identifica el servicio y lee el banner que devuelve.

Solo librería estándar de Python.

```
  Escaneando 127.0.0.1 · 25 puertos · 100 hilos
  IP: 127.0.0.1

     22  SSH
        SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13
    443  HTTPS
  ! 3306  MySQL
        5.7.44-log

  3 abiertos de 25 · 0.4s

  Los marcados con ! no deberían verse desde internet.
```

> Este código lo escribí hace tiempo para entender cómo funcionan los sockets por dentro. Acabo de abrir GitHub y estoy subiendo lo que tenía guardado en local.

## Uso

```bash
python3 main.py scanme.nmap.org
```

Los 25 puertos más habituales.

```bash
python3 main.py 192.168.1.1 -p 1-1000
python3 main.py miweb.com -p 22,80,443
python3 main.py 10.0.0.5 -t 200 --timeout 0.5
```

| Opción | Qué hace |
|---|---|
| `-p` | Puertos: `80`, `1-1000` o `22,80,443` |
| `-t` | Hilos simultáneos (100 por defecto) |
| `--timeout` | Segundos de espera por puerto |
| `--sin-banner` | Más rápido, solo dice qué está abierto |

## Cómo funciona

Un puerto abierto es simplemente un proceso escuchando conexiones TCP. Para saber si lo está, se intenta el saludo inicial del protocolo:

```python
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1.0)
if s.connect_ex((ip, puerto)) == 0:
    # alguien respondió
```

Uso `connect_ex` en vez de `connect` porque devuelve un código de error en lugar de lanzar una excepción. Con miles de puertos cerrados, gestionar excepciones es más lento y más ruidoso.

### Por qué hilos

Escanear 1000 puertos en serie con timeout de 1 segundo tarda, en el peor caso, 1000 segundos. Con 100 hilos baja a unos 10.

Funciona porque esto es I/O-bound: los hilos pasan casi todo el tiempo esperando respuesta de la red, no calculando. Ahí el GIL de Python no molesta — se libera durante las operaciones de red. Con tareas de CPU intensiva habría que usar procesos.

### Banners

Muchos servicios se identifican solos nada más conectar:

```
SSH-2.0-OpenSSH_9.6p1 Ubuntu-3ubuntu13
220 ProFTPD Server (Debian)
```

Los servidores HTTP no: hay que pedírselo con `HEAD / HTTP/1.0`.

El banner delata la versión exacta del software. Si esa versión tiene un CVE conocido, ya sabes por dónde entrar. Por eso en producción conviene ocultarlos.

## Puertos marcados con `!`

Bases de datos, escritorio remoto, compartición de archivos: servicios que en una máquina expuesta a internet suelen ser un descuido de configuración más que una decisión.

`23` Telnet · `135` `139` `445` Windows · `1433` `3306` `5432` `27017` `6379` bases de datos · `3389` RDP · `5900` VNC

## Tests

```bash
python3 -m unittest test_escaner -v
```

13 tests. Los de red levantan un socket real en `127.0.0.1` con puerto `0` — el sistema asigna uno libre, así que no dependen de que haya nada corriendo.

## Legalidad

Escanear puertos de máquinas ajenas sin permiso puede constituir delito. En España entra dentro del artículo 197 bis del Código Penal.

Úsalo en tu red, en tus servidores, o en `scanme.nmap.org`, que existe precisamente para practicar.

## Limitaciones

Solo TCP connect, que es el método más ruidoso: completa el handshake entero y queda registrado en los logs del objetivo. Un SYN scan sería más discreto pero necesita sockets raw y permisos de root.

No detecta UDP, no hace fingerprinting de sistema operativo, no evade firewalls.

## Pendiente

- [ ] Exportar a JSON
- [ ] Escaneo UDP
- [ ] Rangos de red (192.168.1.0/24)
- [ ] Contrastar versiones con CVEs conocidos

---

Milagrosa Rivero · [github.com/Milarm03](https://github.com/Milarm03)
