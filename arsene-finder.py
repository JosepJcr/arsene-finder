#!/usr/bin/env python3
"""
Arsène Finder - Passive Login Hunter & Deep Dig v3.0
El ladrón de caballeros del reconocimiento pasivo: localiza paneles, logins y
entornos ocultos sin tocar la infraestructura del objetivo (Zero-Traffic).

Motores (fuentes pasivas, en paralelo):
    RapidDNS, CertSpotter, HackerTarget, URLScan, crt.sh y AlienVault OTX.
Dig profundo: auditoría DNS mediante DNS-over-HTTPS (Cloudflare 1.1.1.1).

Proyecto renombrado desde "subcat-hunter". No utiliza ni depende de Subcat.
"""

import concurrent.futures
import json
import os
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request
from typing import Dict, List, Optional, Set, Tuple

APP_NAME = "Arsène Finder"
APP_VERSION = "3.0"
APP_TAGLINE = "Passive Login Hunter & Deep Dig"

# Colores ANSI para la terminal
CYAN = "\033[96m"
MAGENTA = "\033[95m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RED = "\033[91m"
WHITE = "\033[97m"
BOLD = "\033[1m"
RESET = "\033[0m"

YES_ANSWERS = ("s", "si", "sí", "y", "yes")


def setup_terminal() -> None:
    """Prepara la consola: UTF-8 para acentos y ANSI activo en Windows."""
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass
    if os.name == "nt":
        os.system("")  # activa el procesado de secuencias ANSI en cmd/PowerShell


def get_current_user() -> str:
    """Detecta de forma dinámica el usuario del sistema (Linux/WSL/Windows)."""
    user = os.environ.get("USER") or os.environ.get("USERNAME")
    if not user:
        try:
            import getpass
            user = getpass.getuser()
        except Exception:
            user = "auditor"
    return user


# --- Banner: emblema y rótulo de Arsène ---------------------------------------
# Emblema generado a partir del logo (caracteres Braille: 2x4 puntos por celda).
EMBLEM_ART = [
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⣾⣿⣿⣿⣷⣶⣤⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣠⣤⣿⣿⣿⣿⣿⣿⣿⣿⣿⡟⠿⣶⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣴⣾⠿⠟⢋⡉⣿⣿⣿⣿⣿⣿⣿⣿⣿⠇⠀⣸⣿⣿⣦⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠀⢀⣴⣾⠟⢋⣤⠶⠟⠋⢱⣿⣿⣿⣿⣿⣿⣿⣿⡟⠀⢰⣿⣿⣿⠟⠻⣷⣦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⢀⣴⡿⠋⣡⡾⠋⠁⣀⣀⣤⣾⣿⣿⣿⣿⣿⣿⣿⣿⠁⢀⣿⣿⣿⠃⠙⢷⣄⠙⢿⣦⡀⠀⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⣠⣾⠟⣠⡾⠁⡀⣴⣿⣿⣿⣿⣿⣿⣿⣷⣮⣝⠻⢿⡇⠀⣸⣿⣿⠇⠀⠀⠀⠉⢷⣄⠻⣷⣄⠀⠀⠀⠀⠀⠀",
    "⠀⠀⣰⣿⠃⣼⠋⠀⠀⢿⣿⣿⣿⣿⣟⣛⡛⢿⣿⣿⣿⣿⣦⡙⢷⣿⣿⡿⠀⠀⠀⠀⠀⠀⠹⣧⠘⣿⣆⠀⠀⠀⠀⠀",
    "⠀⢰⣿⠃⣼⠃⠀⠀⠀⠀⣩⣿⣿⣟⣭⣭⣙⢷⣿⣿⠿⠿⣿⣿⣶⣝⠻⣧⡀⠀⠀⠀⠀⠀⠀⠘⣧⠘⣿⡆⠀⠀⠀⠀",
    "⢀⣿⠇⣸⠇⠀⠀⠀⠀⢸⢻⣿⣿⣿⠋⣽⢿⣿⡏⠀⠀⠰⣶⣿⣿⣿⣷⣮⣛⣷⣄⠀⢀⡀⠀⠀⢹⣇⢸⣿⡀⠀⠀⠀",
    "⢸⣿⢀⡟⠀⠀⠀⠀⠀⠀⠈⢿⣿⣿⣧⡈⠀⠙⠓⠀⠀⠀⠻⠿⠟⠛⣿⡿⠈⢿⣶⡶⣤⠘⢦⣀⠀⣿⡀⣿⡇⠀⠀⠀",
    "⣿⡇⢸⡇⠀⠀⠀⠀⠀⠀⠐⢚⣿⣿⡏⠉⡇⠀⠀⠀⠀⠀⠀⠀⠠⣄⡨⠀⠀⠈⢻⣿⠃⡔⢁⠌⠱⠾⡇⢹⣷⠀⠀⠀",
    "⣿⡇⢸⡇⠀⠀⠀⠀⠀⣤⣄⣉⠻⢏⡀⠀⠳⣄⠀⠀⠀⠀⠐⠲⢤⠇⠀⠀⠀⠀⠈⣿⣠⠀⠆⣠⡶⢀⡇⢸⣿⠀⠀⠀",
    "⢿⣧⢸⡇⠀⠀⠀⠀⠀⣿⣿⣿⣿⣶⣌⠑⠢⢽⣷⣦⣀⠀⠀⠘⠃⠀⠀⠀⠀⠀⠀⢻⣿⣾⠿⠃⠀⢸⡇⣼⡟⠀⠀⠀",
    "⢸⣿⡀⣷⠀⠀⠀⠀⢀⣿⣿⣿⣿⣿⣿⣿⣦⠀⠈⠻⣿⣿⠶⠞⠀⠀⠀⠀⠀⠀⠀⠈⢻⣇⠀⠀⢀⣿⢀⣿⡇⠀⠀⠀",
    "⠀⢿⣧⠸⣇⠀⠀⠴⠛⠛⠛⠛⠻⠿⢿⣿⣿⣷⡄⠀⣾⣿⣧⣴⣶⡆⠀⠀⠀⠀⠀⠀⢘⣿⡓⠂⠠⣇⣼⡿⠀⠀⠀⠀",
    "⠀⠈⣿⣇⠹⣶⣾⣿⣿⣿⣿⣿⣿⣷⣶⣬⣝⣿⣿⡌⢿⣿⠿⣿⣿⣇⡀⠀⠀⠀⠀⠀⠸⠉⠛⠓⠞⣿⣿⠃⠀⠀⠀⠀",
    "⠀⠀⠈⢿⣧⡘⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣻⢿⣿⣿⣌⠁⠀⠈⢿⣿⣿⣦⣄⠀⠀⠀⢰⣆⠀⢀⣼⡿⠃⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠈⠻⣷⣄⠻⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣍⠻⣿⣷⡄⠀⠈⣿⣿⣷⣄⡀⠀⠀⣾⠟⣱⣾⣿⠁⠀⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠙⢿⣷⣄⡙⠿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣜⢿⣿⣦⠀⠘⣿⣿⣿⣿⡷⠈⣡⣾⣿⣯⡉⠳⣄⠀⠀⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠀⠀⠈⠻⢿⣶⣬⣙⠛⠿⢿⣿⠟⣩⣤⣶⣤⣍⠻⣧⠀⠻⠛⢋⣡⣶⣿⠟⠛⢿⣿⣿⣦⡈⠳⣄⠀⠀⠀",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣉⣛⣿⣿⣶⣶⡄⣼⣿⡟⠉⢹⣿⣧⢠⣴⣶⣿⣿⣛⣉⠀⠀⠀⠀⠙⢿⣿⣿⣦⡌⠳⣤⠀",
    "⠀⠀⠀⠀⠠⠤⠤⠤⠤⠤⠤⠤⠤⠤⠤⢿⡇⢿⣿⡟⠀⢻⣿⣿⢠⣿⠭⠭⠭⠭⠭⠤⠤⠤⠤⠤⠄⠙⢿⣿⣿⣷⣼⣷",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠛⠛⠛⠛⠛⠛⠓⠈⠻⣷⠶⠾⠟⠁⠚⠛⠒⠒⠒⠒⠒⠀⠀⠀⠀⠀⠀⠀⠀⠙⠿⣿⡿⠋",
]

WORDMARK = [
    "                          ██╗",
    "                           ╚██╗",
    " █████╗ ██████╗ ███████╗███████╗███╗   ██╗███████╗",
    "██╔══██╗██╔══██╗██╔════╝██╔════╝████╗  ██║██╔════╝",
    "███████║██████╔╝███████╗█████╗  ██╔██╗ ██║█████╗",
    "██╔══██║██╔══██╗╚════██║██╔══╝  ██║╚██╗██║██╔══╝",
    "██║  ██║██║  ██║███████║███████╗██║ ╚████║███████╗",
    "╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═╝  ╚═══╝╚══════╝",
]

# Versión de reserva en ASCII puro para consolas sin soporte Unicode
ASCII_ART = [
    r"          _______",
    r"         |     | |         _                           ",
    r"         |     | |        / \   _ __ ___  ___ _ __   ___ ",
    r"        _|_____|_|_      / _ \ | '__/ __|/ _ \ '_ \ / _ \ ",
    r"       (___________)    / ___ \| |  \__ \  __/ | | |  __/",
    r"          (o)-(o)      /_/   \_\_|  |___/\___|_| |_|\___|",
    r"            \_/                        F  I  N  D  E  R",
]

# Degradado dorado (paleta de 256 colores) para el rótulo
GOLD = [230, 230, 229, 222, 220, 214, 178, 136]
EMBLEM_WIDTH = 44
GAP = "    "


def supports_unicode_art() -> bool:
    """Decide si la consola puede dibujar el arte Unicode (Braille y bloques)."""
    if os.environ.get("ARSENE_ASCII"):
        return False
    if os.name == "nt" and not os.environ.get("WT_SESSION"):
        return False  # la consola clásica de Windows no suele tener Braille
    try:
        "".join(EMBLEM_ART + WORDMARK).encode(sys.stdout.encoding or "ascii")
    except (UnicodeEncodeError, LookupError):
        return False
    return True


def banner_info(username: str) -> List[str]:
    """Líneas informativas que acompañan al rótulo (máx. ~54 columnas)."""
    rule = f"{YELLOW}{'─' * 50}{RESET}"
    return [
        f"{BOLD}{WHITE}─────────────  F   I   N   D   E   R  ────────────{RESET}",
        "",
        f"{BOLD}{YELLOW}{APP_TAGLINE}{RESET}  {WHITE}v{APP_VERSION}{RESET}",
        rule,
        f"{CYAN}◆{RESET} {len(ENGINES)} fuentes OSINT en paralelo",
        f"{CYAN}◆{RESET} Dig profundo vía DNS-over-HTTPS",
        f"{CYAN}◆{RESET} Cero tráfico directo al objetivo",
        rule,
        f"{GREEN}Bonsoir, {BOLD}{MAGENTA}{username}{RESET}{GREEN}. "
        f"Hoy el botín son los subdominios.{RESET}",
        f"{WHITE}\"Un ladrón de caballeros no deja huellas.\"{RESET}",
    ]


def get_banner(username: str, width: Optional[int] = None,
               unicode_art: Optional[bool] = None) -> str:
    """Genera la cabecera adaptada al ancho y a las capacidades de la terminal."""
    if width is None:
        width = shutil.get_terminal_size((110, 30)).columns
    if unicode_art is None:
        unicode_art = supports_unicode_art()

    if not unicode_art or width < 54:
        lines = []
        if width >= 62:
            lines += [f"{YELLOW}{row}{RESET}" for row in ASCII_ART]
        else:
            lines.append(f"{BOLD}{YELLOW}[ ARSENE FINDER ]{RESET}")
        lines += ["", f"  {APP_TAGLINE} v{APP_VERSION}",
                  f"  {GREEN}Bonsoir, {username}.{RESET}"]
        return "\n" + "\n".join(lines) + "\n"

    mark = []
    for color, row in zip(GOLD, WORDMARK):
        # letras en oro vivo; el contorno (sombra) en bronce oscuro
        painted = re.sub(r"[╗╔╝╚═║]+",
                         lambda m, c=color: f"\033[38;5;94m{m.group()}\033[38;5;{c}m", row)
        mark.append(f"{BOLD}\033[38;5;{color}m{painted}{RESET}")
    side = mark + banner_info(username)
    emblem = [f"{WHITE}{row}{RESET}" for row in EMBLEM_ART]

    if width >= EMBLEM_WIDTH + len(GAP) + 56:  # emblema y texto en paralelo
        top = (len(emblem) - len(side)) // 2
        side = [""] * top + side + [""] * (len(emblem) - len(side) - top)
        lines = [f"{art}{GAP}{text}" for art, text in zip(emblem, side)]
    elif width >= 66:  # apilado: emblema centrado sobre el texto
        lines = ["    " + row for row in emblem] + [""] + side
    else:  # ventana estrecha: solo el texto
        lines = side[:9] + side[10:12]
    return "\n" + "\n".join(lines) + "\n"


# Palabras clave para identificar portales, logins, accesos y entornos sensibles
DEFAULT_KEYWORDS = [
    "admin", "login", "portal", "auth", "sso", "panel", "access",
    "vpn", "gateway", "dashboard", "intranet", "corp", "internal",
    "dev", "stage", "staging", "test", "qa", "cpanel", "webmail",
    "secure", "remote", "idp", "saml", "oauth", "identity",
    "keycloak", "okta", "manage", "control", "jira", "confluence",
    "jenkins", "grafana", "kibana", "vault", "git", "gitlab", "api-dev"
]

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")

MULTI_PART_TLDS = {
    "co.uk", "org.uk", "gov.uk", "ac.uk",
    "com.es", "nom.es", "org.es", "gob.es", "edu.es",
    "com.mx", "org.mx", "gob.mx", "edu.mx",
    "com.ar", "org.ar", "gov.ar", "com.co", "com.br",
    "co.jp", "com.au", "com.pe", "com.ve", "com.uy"
}


def clean_domain(raw_domain: str) -> str:
    """Limpia el dominio introducido eliminando protocolos, barras y puertos."""
    domain = raw_domain.strip().lower()
    domain = re.sub(r"^https?://", "", domain)
    domain = domain.split("/")[0]
    domain = domain.split(":")[0]
    return domain.strip()


def extract_apex_domain(domain: str) -> str:
    """Obtiene el dominio raíz (apex) a partir de un subdominio."""
    parts = domain.split(".")
    if len(parts) <= 2:
        return domain
    two_tld = ".".join(parts[-2:])
    if two_tld in MULTI_PART_TLDS and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def fetch_url(url: str, timeout: int = 8) -> str:
    """Petición GET HTTP rápida con cabecera estándar de navegador."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/json,application/xhtml+xml,*/*",
        "Accept-Language": "en-US,en;q=0.9,es;q=0.8"
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="ignore")


def normalize_subdomain(name: str, target: str) -> str:
    """Limpia y valida que el subdominio pertenezca al objetivo."""
    name = name.strip().lower()
    name = re.sub(r"^\*\.", "", name)
    name = re.sub(r"^https?://", "", name)
    name = name.split("/")[0].split(":")[0]
    if (name.endswith("." + target) or name == target) and len(name) > len(target):
        return name
    return ""


# --- Motores de búsqueda pasiva ---------------------------------------------

def query_rapiddns(domain: str) -> Tuple[str, Set[str]]:
    subdomains: Set[str] = set()
    try:
        url = f"https://rapiddns.io/subdomain/{urllib.parse.quote(domain)}?full=1"
        html = fetch_url(url, timeout=9)
        matches = re.findall(rf'[\w\.-]+\.{re.escape(domain)}', html)
        for m in matches:
            sub = normalize_subdomain(m, domain)
            if sub:
                subdomains.add(sub)
    except Exception:
        pass
    return "RapidDNS", subdomains


def query_certspotter(domain: str) -> Tuple[str, Set[str]]:
    subdomains: Set[str] = set()
    try:
        url = (f"https://api.certspotter.com/v1/issuances?domain={urllib.parse.quote(domain)}"
               f"&include_subdomains=true&expand=dns_names")
        content = fetch_url(url, timeout=9)
        data = json.loads(content)
        for entry in data:
            for name in entry.get("dns_names", []):
                sub = normalize_subdomain(name, domain)
                if sub:
                    subdomains.add(sub)
    except Exception:
        pass
    return "CertSpotter", subdomains


def query_hackertarget(domain: str) -> Tuple[str, Set[str]]:
    subdomains: Set[str] = set()
    try:
        url = f"https://api.hackertarget.com/hostsearch/?q={urllib.parse.quote(domain)}"
        content = fetch_url(url, timeout=8)
        for line in content.splitlines():
            parts = line.split(",")
            if parts:
                sub = normalize_subdomain(parts[0], domain)
                if sub:
                    subdomains.add(sub)
    except Exception:
        pass
    return "HackerTarget", subdomains


def query_urlscan(domain: str) -> Tuple[str, Set[str]]:
    subdomains: Set[str] = set()
    try:
        url = f"https://urlscan.io/api/v1/search/?q=domain:{urllib.parse.quote(domain)}&size=100"
        content = fetch_url(url, timeout=9)
        data = json.loads(content)
        for result in data.get("results", []):
            page = result.get("page", {})
            host = page.get("domain", "")
            sub = normalize_subdomain(host, domain)
            if sub:
                subdomains.add(sub)
    except Exception:
        pass
    return "URLScan", subdomains


def query_crt_sh(domain: str) -> Tuple[str, Set[str]]:
    subdomains: Set[str] = set()
    try:
        url = f"https://crt.sh/?q=%25.{urllib.parse.quote(domain)}&output=json"
        content = fetch_url(url, timeout=10)
        data = json.loads(content)
        for entry in data:
            name_val = entry.get("name_value", "")
            for name in name_val.split("\n"):
                sub = normalize_subdomain(name, domain)
                if sub:
                    subdomains.add(sub)
    except Exception:
        pass
    return "crt.sh", subdomains


def query_alienvault(domain: str) -> Tuple[str, Set[str]]:
    subdomains: Set[str] = set()
    try:
        url = (f"https://otx.alienvault.com/api/v1/indicators/domain/"
               f"{urllib.parse.quote(domain)}/passive_dns")
        content = fetch_url(url, timeout=7)
        data = json.loads(content)
        for record in data.get("passive_dns", []):
            host = record.get("hostname", "")
            sub = normalize_subdomain(host, domain)
            if sub:
                subdomains.add(sub)
    except Exception:
        pass
    return "AlienVault", subdomains


ENGINES = [query_rapiddns, query_certspotter, query_hackertarget,
           query_urlscan, query_crt_sh, query_alienvault]


def run_parallel_scan(domain: str) -> Set[str]:
    """Ejecuta los motores pasivos en paralelo."""
    all_subs: Set[str] = set()
    print(f"\n{YELLOW}[*] Iniciando consultas pasivas en paralelo (Zero-Traffic)...{RESET}")
    start_time = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(ENGINES)) as executor:
        futures = {executor.submit(e, domain): e for e in ENGINES}
        for future in concurrent.futures.as_completed(futures):
            try:
                name, results = future.result()
                if results:
                    print(f"  {GREEN}[+]{RESET} {BOLD}{name:<13}{RESET}: "
                          f"{GREEN}{len(results):>3} subdominios{RESET}")
                    all_subs |= results
                else:
                    print(f"  {YELLOW}[-]{RESET} {name:<13}: "
                          f"Sin resultados o temporalmente inaccesible")
            except Exception as e:
                print(f"  {RED}[-]{RESET} Error en motor: {e}")

    elapsed = round(time.time() - start_time, 2)
    print(f"{CYAN}[OK] Escaneo completado en {elapsed}s | "
          f"Total únicos: {BOLD}{len(all_subs)}{RESET}\n")
    return all_subs


# --- Motor de Dig Profundo (DNS over HTTPS / DoH pasivo) ----------------------

def doh_query(name: str, rtype: str, timeout: int = 5) -> List[str]:
    """Consulta DoH pública (Cloudflare / 1.1.1.1) para mantener el tráfico 100% pasivo."""
    url = f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(name)}&type={rtype}"
    headers = {"Accept": "application/dns-json", "User-Agent": USER_AGENT}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
            answers = data.get("Answer", [])
            return [a.get("data", "").strip('"') for a in answers if "data" in a]
    except Exception:
        return []


def detect_saas(record: str) -> str:
    """Devuelve una etiqueta coloreada si el registro delata un servicio SaaS."""
    r = record.lower()
    if "v=spf1" in r:
        return f" {YELLOW}[SPF / Entrega de correo]{RESET}"
    if "docusign" in r:
        return f" {MAGENTA}[DocuSign Cloud]{RESET}"
    if "google" in r:
        return f" {GREEN}[Google Workspace / Cloud]{RESET}"
    if "ms=" in r or "office" in r:
        return f" {CYAN}[Microsoft 365 / Azure]{RESET}"
    if "atlassian" in r:
        return f" {YELLOW}[Atlassian / Jira]{RESET}"
    if "okta" in r:
        return f" {RED}[Okta Identity SSO]{RESET}"
    if "zoom" in r:
        return f" {CYAN}[Zoom Enterprise]{RESET}"
    if "proofpoint" in r:
        return f" {MAGENTA}[Proofpoint]{RESET}"
    if "zendesk" in r:
        return f" {GREEN}[Zendesk]{RESET}"
    return ""


def dmarc_policy_tag(record: str) -> str:
    """Extrae la política p= de un registro DMARC y la colorea según su dureza."""
    match = re.search(r"\bp=(\w+)", record.lower())
    if not match:
        return ""
    policy = match.group(1)
    color = {"reject": GREEN, "quarantine": YELLOW, "none": RED}.get(policy, CYAN)
    return f" {color}[p={policy}]{RESET}"


def run_deep_dig(domain: str) -> Dict[str, List[str]]:
    """Ejecuta una auditoría DNS exhaustiva y pasiva del dominio objetivo."""
    print(f"\n{MAGENTA}============================================================{RESET}")
    print(f" {BOLD}DIG PROFUNDO: AUDITORÍA DE INFRAESTRUCTURA DNS ({domain}){RESET}")
    print(f" (Consultas vía DNS-over-HTTPS de Cloudflare - Sin contacto directo con el objetivo)")
    print(f"{MAGENTA}============================================================{RESET}")

    dns_report: Dict[str, List[str]] = {}
    record_types = ["NS", "MX", "A", "AAAA", "CNAME", "TXT", "SOA", "CAA"]

    for rtype in record_types:
        records = doh_query(domain, rtype)
        dns_report[rtype] = records
        if records:
            print(f"\n{BOLD}{CYAN}[+] Registros [{rtype}] ({len(records)}):{RESET}")
            for rec in records:
                print(f"  {rec}{detect_saas(rec)}")
        else:
            print(f"{YELLOW}[-] Registros [{rtype}]: (No configurado o privado){RESET}")

    dmarc_domain = f"_dmarc.{domain}"
    dmarc_records = doh_query(dmarc_domain, "TXT")
    dns_report["DMARC"] = dmarc_records

    print(f"\n{BOLD}{CYAN}[+] Política de seguridad DMARC ({dmarc_domain}):{RESET}")
    if dmarc_records:
        for d in dmarc_records:
            print(f"  {d} {GREEN}[Configurado]{RESET}{dmarc_policy_tag(d)}")
    else:
        print(f"  {RED}[!] No se detectó registro DMARC público{RESET}")

    return dns_report


def cloud_tag_for(cname: str) -> str:
    """Identifica el proveedor cloud a partir de un CNAME."""
    if "okta" in cname:
        return f" {RED}[OKTA SSO]{RESET}"
    if "cloudfront" in cname or "aws" in cname:
        return f" {YELLOW}[AWS CloudFront]{RESET}"
    if "azure" in cname or "trafficmanager" in cname:
        return f" {CYAN}[Azure]{RESET}"
    if "cloudflare" in cname:
        return f" {YELLOW}[Cloudflare]{RESET}"
    if "akamai" in cname or "edgekey" in cname:
        return f" {MAGENTA}[Akamai Edge]{RESET}"
    return ""


def resolve_candidate_logins(candidates: List[Tuple[str, str]]) -> None:
    """Resuelve CNAME e IP para los subdominios de login detectados."""
    if not candidates:
        print(f"\n{YELLOW}[!] No hay candidatos que resolver.{RESET}")
        return

    print(f"\n{YELLOW}[*] Resolviendo CNAME e IPs activas para "
          f"{len(candidates)} candidatos (vía DoH)...{RESET}")
    print("-" * 64)

    for sub, tag in candidates:
        cnames = doh_query(sub, "CNAME", timeout=4)
        ips = doh_query(sub, "A", timeout=4)

        details = []
        for c in cnames:
            c_clean = c.rstrip(".")
            details.append(f"CNAME -> {c_clean}{cloud_tag_for(c_clean)}")

        if ips:
            clean_ips = [ip for ip in ips if not ip.endswith(".")]
            if clean_ips:
                details.append(f"IP -> {', '.join(clean_ips[:2])}")

        status_str = " | ".join(details) if details else f"{YELLOW}(Sin resolución pública directa){RESET}"
        print(f"  {RED}[*]{RESET} {BOLD}{sub:<35}{RESET} [{tag}]: {status_str}")


def filter_by_keywords(subdomains: Set[str], keywords: List[str]) -> List[Tuple[str, str]]:
    """Encuentra subdominios con indicios de logins/paneles y devuelve su etiqueta."""
    matches = []
    for sub in sorted(subdomains):
        prefix = sub.split(".")[0]
        full_sub = sub.lower()

        matched_kw = None
        for kw in keywords:
            if kw in prefix:
                matched_kw = kw
                break
        if not matched_kw:
            for kw in keywords:
                if kw in full_sub:
                    matched_kw = kw
                    break

        if matched_kw:
            matches.append((sub, matched_kw))
    return matches


def save_results(domain: str, matches: List[Tuple[str, str]], all_subs: Set[str],
                 dns_info: Optional[Dict[str, List[str]]] = None) -> None:
    """Exporta el reporte consolidado a archivo de texto."""
    filename = f"{domain}_arsene_report.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("============================================================\n")
            f.write(f" {APP_NAME.upper()} - PASSIVE RECON & DEEP DIG REPORT: {domain}\n")
            f.write(f" Auditor: {get_current_user()} | Fecha: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("============================================================\n\n")

            if dns_info:
                f.write("[+] AUDITORÍA DNS PROFUNDA (DoH):\n")
                for rtype, records in dns_info.items():
                    if records:
                        f.write(f"  [{rtype}]:\n")
                        for r in records:
                            f.write(f"    -> {r}\n")
                f.write("\n")

            f.write(f"[+] CANDIDATOS A PANELES / LOGINS / INTERFACES ({len(matches)}):\n")
            for sub, tag in matches:
                f.write(f"  - {sub} (tag: {tag})\n")

            f.write(f"\n[+] TODOS LOS SUBDOMINIOS DESCUBIERTOS ({len(all_subs)}):\n")
            for s in sorted(all_subs):
                f.write(f"  - {s}\n")

        print(f"\n{GREEN}[+] Reporte completo guardado con éxito en: {BOLD}{filename}{RESET}")
    except IOError as e:
        print(f"\n{RED}[-] Error al escribir el archivo: {e}{RESET}")


def main() -> None:
    setup_terminal()
    username = get_current_user()
    keywords = list(DEFAULT_KEYWORDS)

    print(get_banner(username))
    print(f"  {CYAN}[+] Sesión iniciada, {BOLD}{MAGENTA}{username}{RESET}{CYAN}. "
          f"Todo listo para la operación.{RESET}\n")

    # 1. Entrada de dominio
    raw_domain = input(f"{BOLD}Introduce el dominio a analizar (ej: stats.wnba.com o ejemplo.com): {RESET}")
    domain = clean_domain(raw_domain)

    if not domain or "." not in domain:
        print(f"{RED}[!] Dominio no válido. Saliendo.{RESET}")
        sys.exit(1)

    # Detección inteligente de dominio raíz
    apex = extract_apex_domain(domain)
    target_domain = domain

    if apex != domain:
        print(f"\n{YELLOW}[i] Se ha introducido un subdominio:{RESET} {BOLD}{domain}{RESET}")
        print(f"    Dominio raíz detectado: {BOLD}{GREEN}{apex}{RESET}")
        print(f"\n¿Qué alcance prefieres analizar?")
        print(f"  {BOLD}1.{RESET} {GREEN}Dominio raíz completo '{apex}'{RESET} "
              f"{YELLOW}(Recomendado: audita toda la organización){RESET}")
        print(f"  {BOLD}2.{RESET} Estrictamente el subdominio '{domain}'")
        scope_choice = input(f"\n{BOLD}Selecciona opción (1-2) [Por defecto: 1]: {RESET}").strip()
        if scope_choice != "2":
            target_domain = apex

    all_discovered: Set[str] = set()
    candidate_logins: List[Tuple[str, str]] = []
    dns_audit: Dict[str, List[str]] = {}

    # Menú interactivo por pasos
    while True:
        print(f"\n{CYAN}--- {BOLD}Objetivo fijado: {YELLOW}{target_domain}{RESET}{CYAN} ---{RESET}")
        print(f"  {BOLD}1.{RESET} {GREEN}Escaneo Turbo Multi-Fuente{RESET} (Encontrar logins y paneles pasivos)")
        print(f"  {BOLD}2.{RESET} {MAGENTA}Dig Profundo DNS{RESET} (Auditoría DNS, SaaS Cloud, SPF/DMARC)")
        print(f"  {BOLD}3.{RESET} {BOLD}Escaneo Completo + Dig Profundo{RESET} (Búsqueda + Auditoría total)")
        print(f"  {BOLD}4.{RESET} Resolver CNAME e IPs de los logins encontrados (Descubrir Okta, AWS, etc.)")
        print(f"  {BOLD}5.{RESET} Ver / Añadir palabras clave de filtrado")
        print(f"  {BOLD}6.{RESET} Salir")

        opcion = input(f"\n{BOLD}Selecciona una opción (1-6): {RESET}").strip()

        if opcion == "1":
            all_discovered = run_parallel_scan(target_domain)
            candidate_logins = filter_by_keywords(all_discovered, keywords)
            break

        elif opcion == "2":
            dns_audit = run_deep_dig(target_domain)
            cont = input(f"\n{BOLD}¿Deseas buscar también subdominios y logins ahora? (s/n): {RESET}").strip().lower()
            if cont in YES_ANSWERS:
                all_discovered = run_parallel_scan(target_domain)
                candidate_logins = filter_by_keywords(all_discovered, keywords)
                break

        elif opcion == "3":
            dns_audit = run_deep_dig(target_domain)
            all_discovered = run_parallel_scan(target_domain)
            candidate_logins = filter_by_keywords(all_discovered, keywords)
            break

        elif opcion == "4":
            if not candidate_logins:
                print(f"\n{YELLOW}[i] Ejecutando primero la búsqueda pasiva para obtener candidatos...{RESET}")
                all_discovered = run_parallel_scan(target_domain)
                candidate_logins = filter_by_keywords(all_discovered, keywords)
            resolve_candidate_logins(candidate_logins)
            continue

        elif opcion == "5":
            print(f"\n{YELLOW}Palabras clave configuradas ({len(keywords)}):{RESET}")
            print(", ".join(keywords))
            extra = input("\nIntroduce nuevas palabras separadas por comas (o Enter para mantener): ").strip()
            if extra:
                for w in extra.split(","):
                    w_clean = w.strip().lower()
                    if w_clean and w_clean not in keywords:
                        keywords.append(w_clean)
                print(f"{GREEN}[+] Palabras clave actualizadas.{RESET}")

        elif opcion == "6":
            print(f"{YELLOW}Operación finalizada. Au revoir.{RESET}")
            sys.exit(0)

        else:
            print(f"{RED}[!] Opción inválida. Elige un número del 1 al 6.{RESET}")

    # Mostrar resultados de logins
    if all_discovered:
        print("=" * 64)
        print(f" {BOLD}{MAGENTA}SUBDOMINIOS CANDIDATOS A PANELES / LOGINS ({len(candidate_logins)}){RESET}")
        print("=" * 64)
        if candidate_logins:
            for sub, tag in candidate_logins:
                print(f"  {RED}[!] {BOLD}{sub:<40}{RESET} {CYAN}[tag: {tag}]{RESET}")
        else:
            print(f"  {YELLOW}(No se encontraron coincidencias con las palabras clave de acceso){RESET}")

        if candidate_logins:
            check_cname = input(f"\n{BOLD}¿Deseas resolver CNAME/IP de estos {len(candidate_logins)} "
                                f"accesos para ver qué nubes usan? (s/n): {RESET}").strip().lower()
            if check_cname in YES_ANSWERS:
                resolve_candidate_logins(candidate_logins)

    # Ofrecer exportación
    print("\n" + "-" * 64)
    guardar = input(f"{BOLD}¿Deseas exportar el reporte consolidado a un archivo? (s/n): {RESET}").strip().lower()
    if guardar in YES_ANSWERS:
        save_results(target_domain, candidate_logins, all_discovered, dns_audit)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n{YELLOW}[!] Operación cancelada por el usuario. Au revoir.{RESET}")
        sys.exit(130)
