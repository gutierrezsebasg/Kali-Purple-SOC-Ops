#!/usr/bin/env python3
import sys
import ipaddress
import subprocess
import datetime

LOG_FILE = "incident_response.log"

def bloquear_ip(ip_str: str) -> None:
    # 1. Validación estricta de formato IP (previene inyección de comandos)
    try:
        ip_valida = str(ipaddress.ip_address(ip_str))
    except ValueError:
        print(f"[-] Error: '{ip_str}' no es una dirección IP válida.")
        sys.exit(1)

    print(f"[+] Iniciando protocolo de contención para IP: {ip_valida}")

    # 2. Verificar si la regla ya existe para evitar duplicados
    check = subprocess.run(
        ["sudo", "iptables", "-C", "INPUT", "-s", ip_valida, "-j", "DROP"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if check.returncode == 0:
        print(f"[!] La IP {ip_valida} ya se encuentra bloqueada en INPUT.")
        return

    # 3. Inserción prioritaria (-I INPUT 1) antes de posibles reglas ACCEPT
    res = subprocess.run(
        ["sudo", "iptables", "-I", "INPUT", "1", "-s", ip_valida, "-j", "DROP"]
    )

    if res.returncode == 0:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] SUCCESS: IP {ip_valida} bloqueada en Firewall.\n"
        with open(LOG_FILE, "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)
        print(f"[+] Contención ejecutada y registrada en {LOG_FILE}")
    else:
        print("[-] Error al aplicar la regla de contención en iptables.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python3 containment.py <IP>")
        sys.exit(1)
    bloquear_ip(sys.argv[1])
