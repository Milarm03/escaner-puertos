import argparse
import time

from escaner import PUERTOS_COMUNES, escanear, rango

VERDE = "\033[92m"
AMARILLO = "\033[93m"
GRIS = "\033[90m"
FIN = "\033[0m"


def main():
    p = argparse.ArgumentParser(
        description="Escaner de puertos TCP. Usalo solo contra maquinas tuyas."
    )
    p.add_argument("host", help="IP o dominio")
    p.add_argument("-p", "--puertos", help="ej: 80 / 1-1000 / 22,80,443")
    p.add_argument("-t", "--hilos", type=int, default=100)
    p.add_argument("--timeout", type=float, default=1.0)
    p.add_argument("--sin-banner", action="store_true")
    args = p.parse_args()

    puertos = rango(args.puertos) if args.puertos else PUERTOS_COMUNES

    print()
    print(f"  Escaneando {args.host} · {len(puertos)} puertos · {args.hilos} hilos")

    inicio = time.time()
    ip, abiertos = escanear(
        args.host,
        puertos=puertos,
        hilos=args.hilos,
        timeout=args.timeout,
        con_banner=not args.sin_banner,
    )
    tardado = time.time() - inicio

    if ip is None:
        print(f"  No se pudo resolver '{args.host}'.")
        print()
        return

    print(f"  {GRIS}IP: {ip}{FIN}")
    print()

    if not abiertos:
        print(f"  Ningun puerto abierto. ({tardado:.1f}s)")
        print()
        return

    for r in abiertos:
        marca = f"{AMARILLO}!{FIN}" if r["delicado"] else " "
        print(f"  {marca} {VERDE}{r['puerto']:>5}{FIN}  {r['servicio']}")
        if r["banner"]:
            print(f"        {GRIS}{r['banner']}{FIN}")

    print()
    print(f"  {len(abiertos)} abiertos de {len(puertos)} · {tardado:.1f}s")

    delicados = [r for r in abiertos if r["delicado"]]
    if delicados:
        print()
        print(f"  {AMARILLO}Los marcados con ! no deberian verse desde internet.{FIN}")
    print()


if __name__ == "__main__":
    main()
