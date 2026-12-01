<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
  <img src="assets/logo.png" alt="Arsène Finder logo" width="340">
</picture>

# Arsène Finder

**Passive Attack Surface & Hidden Login Hunter**

![version](https://img.shields.io/badge/version-3.0-blue)
![python](https://img.shields.io/badge/python-3.8%2B-brightgreen)
![license](https://img.shields.io/badge/license-MIT-green)
![dependencies](https://img.shields.io/badge/dependencies-none-lightgrey)
![recon](https://img.shields.io/badge/recon-passive-purple)

[Features](#features) • [Installation](#installation) • [Quick Start](#quick-start) • [Menu](#main-menu-reference) • [Examples](#examples) • [Disclaimer](#disclaimer)

</div>

---

Arsène Finder queries **6 public sources** in parallel to discover subdomains, flags likely **admin panels, SSO portals, VPN gateways and staging environments** with 39 built-in keywords, audits DNS over HTTPS and exports a consolidated report, all **without connecting directly to the target's servers**. Like the gentleman thief it is named after, it never knocks on the front door.

## Features

- **6 Passive Engines**: RapidDNS, CertSpotter, HackerTarget, URLScan, crt.sh and AlienVault OTX, queried in parallel
- **Hidden Login Discovery**: 39 built-in keywords, extendable at runtime
- **Deep Dig DNS Audit**: `NS`, `MX`, `A`, `AAAA`, `CNAME`, `TXT`, `SOA`, `CAA` and DMARC via DNS-over-HTTPS
- **SaaS Fingerprinting**: spots markers for Google Workspace, Microsoft 365, Okta, Atlassian, Proofpoint and more
- **DMARC Policy Highlighting**: color-coded `reject`, `quarantine` and `none`
- **Cloud Mapping**: CNAME / IP resolution with Okta, AWS CloudFront, Azure, Cloudflare and Akamai tags
- **Apex Domain Intelligence**: scan the whole organization or only the subdomain you entered
- **Report Export**: plain-text report with DNS audit, candidates and all subdomains
- **Interactive Menu**: no flags to memorize
- **Zero Dependencies**: a single file using only the Python standard library

<details>
<summary><b>Terminal banner</b></summary>

```
             ___________________
            |   _____________   |
            |  |             |  |         A R S È N E   F I N D E R
            |  |_____________|  |         Passive Login Hunter & Deep Dig v3.0
            |===================|
        ____|___________________|____     >> Bonsoir, auditor. Hoy el botín son los subdominios. <<
       (_____________________________)
           .-'''''''''''''''''''-.        [ OSINT multi-fuente | Dig profundo | Cero tráfico al objetivo ]
          /  .-----.       .-----.  \
         |  /  ___  \_____/  ___  \  |    "Un ladrón de caballeros no deja huellas."
         |  \ (_O_) /     \ (_O_) /  |
          \  '-----'   ^   '-----'  /
           '-.     ~~~~~~~~~~~    .-'
              '-._____________.-'
```

</details>

> **Language note:** the documentation is in English, while the interactive interface (menus, prompts and messages) is in Spanish. Every menu entry is translated in this README so you can follow along.

> **History:** previously published as `subcat-hunter`. It does **not** use, wrap, bundle or depend on the Subcat tool; see [Engines](#engines-passive-sources).

---

## Table of Contents

- [Zero-Traffic Philosophy](#zero-traffic-philosophy)
- [Features](#features)
- [Engines (Passive Sources)](#engines-passive-sources)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Session Flow](#session-flow)
- [Target Input and Scope Selection](#target-input-and-scope-selection)
- [Main Menu Reference](#main-menu-reference)
- [Deep Dig (DNS Audit)](#deep-dig-dns-audit)
- [Keyword Classification](#keyword-classification)
- [CNAME / IP Resolution and Cloud Detection](#cname--ip-resolution-and-cloud-detection)
- [Report Export](#report-export)
- [Examples](#examples)
- [Terminal Behavior and Exit Codes](#terminal-behavior-and-exit-codes)
- [Limitations and Troubleshooting](#limitations-and-troubleshooting)
- [Defensive Applications](#defensive-applications)
- [Disclaimer](#disclaimer)
- [License](#license)

---

## Zero-Traffic Philosophy

Unlike active scanners that flood targets with HTTP requests or DNS brute-force queries, Arsène Finder follows a strict **zero-contact model** towards the target:

1. **No direct HTTP/HTTPS connections** to the target domain or its IP space.
2. **No queries from your machine to the target's authoritative nameservers.**
3. **Public data only.** Subdomains come from Certificate Transparency (CT) logs, passive DNS datasets and public web-scan archives.
4. **DNS-over-HTTPS (DoH) through Cloudflare** (`cloudflare-dns.com`, i.e. `1.1.1.1`). All record lookups are sent to Cloudflare's public resolver over HTTPS.

What this means in practice: your IP address only ever talks to the third-party services listed below and to Cloudflare. The target never sees your address. Note that Cloudflare's resolver performs recursive lookups on your behalf, so the target's authoritative servers may see a query coming from Cloudflare — never from you — exactly as they would for any ordinary visitor of the internet. The third-party sources may log your requests, as any web service does.

---

## Engines (Passive Sources)

The engines are exactly these six public services. Arsène Finder queries their public endpoints directly; no external reconnaissance program needs to be installed.

| # | Engine | What it provides | Endpoint used | Timeout |
|---|--------|------------------|---------------|---------|
| 1 | **RapidDNS** | Large passive DNS dataset | `rapiddns.io/subdomain/<domain>?full=1` (HTML, parsed with a regex) | 9 s |
| 2 | **CertSpotter** (SSLMate) | Certificate Transparency issuances | `api.certspotter.com/v1/issuances` with `include_subdomains=true&expand=dns_names` | 9 s |
| 3 | **HackerTarget** | Historical DNS host search | `api.hackertarget.com/hostsearch/?q=<domain>` (CSV lines) | 8 s |
| 4 | **URLScan.io** | Public web-scan archive (up to 100 results) | `urlscan.io/api/v1/search/?q=domain:<domain>&size=100` | 9 s |
| 5 | **crt.sh** | Sectigo CT log archive | `crt.sh/?q=%25.<domain>&output=json` | 10 s |
| 6 | **AlienVault OTX** | Passive DNS indicator records | `otx.alienvault.com/api/v1/indicators/domain/<domain>/passive_dns` | 7 s |

How the engines behave:

- All six run **concurrently**; total time is roughly that of the slowest engine, not the sum.
- Every result is **normalized**: wildcards (`*.`), protocols, paths and ports are stripped, and a name is kept only if it ends with `.<target>` and is longer than the target itself (so the apex domain is never listed as a subdomain).
- Results from all engines are **merged and de-duplicated** into one set of unique subdomains.
- An engine that times out, is rate-limited or is down is reported as `Sin resultados o temporalmente inaccesible` (no results or temporarily unreachable) and does not stop the others.

> **Relationship to Subcat:** this tool does not call Subcat in any way and is not affiliated with its authors. Earlier versions of this README described it as a wrapper, which did not match the code. The only engines are the six sources above.

---

## Requirements

- **Python 3.8+**
- Internet access to the six sources and to `cloudflare-dns.com`
- No third-party Python packages (standard library only)
- A terminal with ANSI color support (Linux, macOS, WSL, Windows Terminal, PowerShell; ANSI is auto-enabled on Windows)

---

## Installation

```bash
git clone https://github.com/JosepJcr/arsene-finder
cd arsene-finder
chmod +x arsene-finder.py
```

---

## Quick Start

```bash
python3 arsene-finder.py
# or, after chmod +x
./arsene-finder.py
```

The tool is fully interactive: enter a target, pick a menu option, and follow the prompts.

---

## Session Flow

```
  Banner + greeting
        │
        ▼
  Enter target domain ──► invalid? ──► exit (code 1)
        │
        ▼
  Subdomain entered? ──► choose scope (apex vs. exact host)
        │
        ▼
  ┌─────────────── Main menu (loop) ────────────────┐
  │  1  Turbo scan ─────────────┐                   │
  │  2  Deep Dig ──► scan too? ─┤ yes               │
  │  3  Full scan + Deep Dig ───┤                   │
  │  4  Resolve CNAME/IP ──► back to menu           │
  │  5  Keywords ──────────► back to menu           │
  │  6  Exit ──► program ends (no export)           │
  └─────────────────────────────┼───────────────────┘
                                ▼
                 Candidate list (keyword matches)
                                ▼
              Resolve CNAME/IP of candidates? (s/n)
                                ▼
                    Export report? (s/n)
```

Options **1**, **3** and **2 → "yes"** end the menu loop and lead to the results screen. Options **4** and **5**, an invalid choice, and **2 → "no"** return to the menu.

---

## Target Input and Scope Selection

**Prompt:** `Introduce el dominio a analizar` (enter the domain to analyze)

The input is cleaned automatically, so all of these are accepted:

| You type | Used as |
|----------|---------|
| `example.com` | `example.com` |
| `HTTPS://Stats.Example.com:8443/login` | `stats.example.com` |
| `  dev.example.co.uk ` | `dev.example.co.uk` |

If the cleaned value is empty or contains no dot, the tool prints `Dominio no válido. Saliendo.` and exits with code `1`.

### Apex detection

If you enter a subdomain, Arsène Finder derives the apex (root) domain and asks which scope to use:

```
[i] Se ha introducido un subdominio: stats.example.com
    Dominio raíz detectado: example.com

¿Qué alcance prefieres analizar?
  1. Dominio raíz completo 'example.com' (Recomendado: audita toda la organización)
  2. Estrictamente el subdominio 'stats.example.com'

Selecciona opción (1-2) [Por defecto: 1]:
```

| Choice | Result |
|--------|--------|
| `1` or Enter (or anything other than `2`) | Target becomes the **apex** — whole organization |
| `2` | Target stays the **exact subdomain** — only hosts under it are reported |

Apex detection understands multi-part public suffixes, so `shop.example.co.uk` resolves to `example.co.uk`, not `co.uk`. Built-in list:

`co.uk`, `org.uk`, `gov.uk`, `ac.uk`, `com.es`, `nom.es`, `org.es`, `gob.es`, `edu.es`, `com.mx`, `org.mx`, `gob.mx`, `edu.mx`, `com.ar`, `org.ar`, `gov.ar`, `com.co`, `com.br`, `co.jp`, `com.au`, `com.pe`, `com.ve`, `com.uy`

The chosen value is shown for the rest of the session in the menu header: `--- Objetivo fijado: <target> ---`.

---

## Main Menu Reference

```
--- Objetivo fijado: example.com ---
  1. Escaneo Turbo Multi-Fuente (Encontrar logins y paneles pasivos)
  2. Dig Profundo DNS (Auditoría DNS, SaaS Cloud, SPF/DMARC)
  3. Escaneo Completo + Dig Profundo (Búsqueda + Auditoría total)
  4. Resolver CNAME e IPs de los logins encontrados (Descubrir Okta, AWS, etc.)
  5. Ver / Añadir palabras clave de filtrado
  6. Salir
```

| Option | English meaning | What it does | After it finishes |
|--------|-----------------|--------------|-------------------|
| **1** | Turbo Multi-Source Scan | Runs the 6 engines in parallel, merges results, filters by keywords. | Goes to the results screen. |
| **2** | Deep Dig DNS | Runs the full DoH DNS audit. Then asks `¿Deseas buscar también subdominios y logins ahora? (s/n)`. | `s`/`si`/`sí`/`y`/`yes` → runs the scan and goes to results. Anything else → back to the menu. |
| **3** | Full Scan + Deep Dig | Runs Deep Dig first, then the multi-source scan, then keyword filtering. | Goes to the results screen. |
| **4** | Resolve CNAME / IPs | Resolves CNAME and A records of the candidate logins and tags the cloud provider. If no candidates exist yet, it **first runs the passive scan** (`Ejecutando primero la búsqueda pasiva...`). | Back to the menu. |
| **5** | View / Add keywords | Prints the active keyword list and lets you append more (comma-separated, Enter keeps the list). | Back to the menu. |
| **6** | Exit | Prints `Operación finalizada. Au revoir.` and quits immediately. | Program ends — **nothing is exported**. |

Any other input prints `Opción inválida. Elige un número del 1 al 6.` and redisplays the menu.

Practical notes:

- Because option 1/3/2→yes ends the menu loop, **adjust keywords (option 5) before scanning**. Keywords are applied at scan time; they are not re-applied to results already collected.
- Using **option 4 first** is a handy shortcut when you only want the cloud map: it scans, resolves, and returns you to the menu. Choose option 1 or 3 afterwards if you also want the results screen and the export prompt.
- The export prompt is only reached through the results screen, so a Deep Dig-only session (option 2 → `n`) cannot be exported on its own; answer `s` to the scan question, or run option 3, to get a full report.

### Results screen

After a scan, if any subdomains were found, the tool prints:

```
================================================================
 SUBDOMINIOS CANDIDATOS A PANELES / LOGINS (8)
================================================================
  [!] login.example.com                    [tag: login]
  ...
```

If no hostname matches a keyword it says `(No se encontraron coincidencias con las palabras clave de acceso)`. When there is at least one candidate it asks:

`¿Deseas resolver CNAME/IP de estos N accesos para ver qué nubes usan? (s/n)`

Finally, always:

`¿Deseas exportar el reporte consolidado a un archivo? (s/n)`

Accepted "yes" answers everywhere: `s`, `si`, `sí`, `y`, `yes` (case-insensitive). Any other answer counts as "no".

---

## Deep Dig (DNS Audit)

Deep Dig (`Dig Profundo`) audits the DNS footprint of the target through Cloudflare's DoH endpoint, with a 5-second timeout per query.

### Records queried

| Record | Why it matters |
|--------|----------------|
| `NS` | Authoritative nameservers — reveals DNS provider (Route 53, Cloudflare, Azure DNS...). |
| `MX` | Mail exchangers — reveals mail platform (Google Workspace, Microsoft 365, Proofpoint...). |
| `A` | IPv4 addresses of the apex. |
| `AAAA` | IPv6 addresses of the apex. |
| `CNAME` | Alias at the queried name, if any. |
| `TXT` | SPF and third-party domain-verification tokens. |
| `SOA` | Zone authority and serial. |
| `CAA` | Which certificate authorities may issue certificates. |
| `_dmarc.<domain>` (`TXT`) | DMARC policy for the domain. |

Types with no answer are shown as `(No configurado o privado)`. Note that a network failure is displayed the same way as an empty record, so an unexpectedly empty result is worth re-running.

### SaaS fingerprinting

Each returned record is scanned for known markers. The **first match wins**, in this order:

| Marker in record (case-insensitive) | Tag shown |
|-------------------------------------|-----------|
| `v=spf1` | `[SPF / Entrega de correo]` (SPF / mail delivery) |
| `docusign` | `[DocuSign Cloud]` |
| `google` | `[Google Workspace / Cloud]` |
| `ms=` or `office` | `[Microsoft 365 / Azure]` |
| `atlassian` | `[Atlassian / Jira]` |
| `okta` | `[Okta Identity SSO]` |
| `zoom` | `[Zoom Enterprise]` |
| `proofpoint` | `[Proofpoint]` |
| `zendesk` | `[Zendesk]` |

### DMARC policy

The `_dmarc` record is printed with `[Configurado]` plus a colored policy tag taken from the `p=` value:

| Policy | Meaning | Color |
|--------|---------|-------|
| `p=reject` | Spoofed mail is rejected | Green |
| `p=quarantine` | Spoofed mail goes to spam | Yellow |
| `p=none` | Monitoring only, no enforcement | Red |

If no record exists: `[!] No se detectó registro DMARC público`.

---

## Keyword Classification

Every discovered hostname is checked against a keyword list to flag likely logins, admin panels and sensitive environments.

### Built-in keywords (39)

```
admin, login, portal, auth, sso, panel, access, vpn, gateway, dashboard,
intranet, corp, internal, dev, stage, staging, test, qa, cpanel, webmail,
secure, remote, idp, saml, oauth, identity, keycloak, okta, manage, control,
jira, confluence, jenkins, grafana, kibana, vault, git, gitlab, api-dev
```

### Matching rules

1. The **first label** (prefix) of the hostname is checked first — e.g. `admin` in `admin-portal.example.com`.
2. If nothing matches, the **full hostname** is checked.
3. Matching is a **case-insensitive substring** test, and the tag shown is the **first keyword in list order** that matches.

Because matching is by substring, short keywords can produce false positives (e.g. `git` in `digital`, `dev` in `device`, `test` in `latest`). Treat the output as candidates to review, not confirmed findings.

### Adding your own keywords (option 5)

```
Palabras clave configuradas (39):
admin, login, portal, ...

Introduce nuevas palabras separadas por comas (o Enter para mantener): payroll, SAP , citrix
[+] Palabras clave actualizadas.
```

- Input is split on commas, trimmed and lower-cased.
- Duplicates and empty entries are ignored.
- New words are appended **after** the defaults, so a default keyword wins when both match.
- Changes live **only for the current session**; they are not saved to disk.

---

## CNAME / IP Resolution and Cloud Detection

For each candidate login the tool queries `CNAME` and `A` through DoH (4-second timeout) and prints the result next to the matched tag:

```
  [*] login.example.com                [login]: CNAME -> example.okta.com [OKTA SSO] | IP -> 104.18.12.5, 104.18.13.5
```

- Every CNAME in the answer is listed (trailing dot removed).
- Up to **2 IP addresses** are shown; entries that are CNAME-chain names (ending in `.`) are filtered out.
- Hosts without a public answer show `(Sin resolución pública directa)`.

### Cloud provider tags

The CNAME target is matched against these markers:

| Marker in CNAME | Tag |
|-----------------|-----|
| `okta` | `[OKTA SSO]` |
| `cloudfront` or `aws` | `[AWS CloudFront]` |
| `azure` or `trafficmanager` | `[Azure]` |
| `cloudflare` | `[Cloudflare]` |
| `akamai` or `edgekey` | `[Akamai Edge]` |

This can be launched from menu option **4** at any time, or from the results screen after a scan.

---

## Report Export

When you answer yes to `¿Deseas exportar el reporte consolidado a un archivo? (s/n)`, a UTF-8 text file is written to the **current working directory**:

```
<target>_arsene_report.txt
```

Structure:

```
============================================================
 ARSÈNE FINDER - PASSIVE RECON & DEEP DIG REPORT: example.com
 Auditor: josep | Fecha: 2026-12-01 18:30:16
============================================================

[+] AUDITORÍA DNS PROFUNDA (DoH):          <- only if Deep Dig was run
  [A]:
    -> 93.184.216.34
  [TXT]:
    -> v=spf1 include:_spf.google.com ~all
  ...

[+] CANDIDATOS A PANELES / LOGINS / INTERFACES (8):
  - login.example.com (tag: login)
  ...

[+] TODOS LOS SUBDOMINIOS DESCUBIERTOS (147):
  - api.example.com
  ...
```

- Only record types that returned data are written in the DNS section.
- The auditor name is the current system user (`USER` / `USERNAME` / `getpass`, falling back to `auditor`).
- An existing file with the same name is overwritten.

---

## Examples

> The interface text is Spanish; English glosses are given in comments.

### 1. Quick passive scan of an organization

```text
$ python3 arsene-finder.py
Introduce el dominio a analizar (ej: stats.wnba.com o ejemplo.com): example.com

--- Objetivo fijado: example.com ---
Selecciona una opción (1-6): 1

[*] Iniciando consultas pasivas en paralelo (Zero-Traffic)...
  [+] URLScan      :  13 subdominios
  [+] HackerTarget :  50 subdominios
  [+] CertSpotter  :  34 subdominios
  [+] RapidDNS     :  85 subdominios
  [+] crt.sh       :  99 subdominios
  [-] AlienVault   : Sin resultados o temporalmente inaccesible
[OK] Escaneo completado en 6.42s | Total únicos: 147

================================================================
 SUBDOMINIOS CANDIDATOS A PANELES / LOGINS (4)
================================================================
  [!] admin-portal.example.com             [tag: admin]
  [!] auth-sso.example.com                 [tag: auth]
  [!] login.example.com                    [tag: login]
  [!] vpn-gateway.example.com              [tag: vpn]

¿Deseas resolver CNAME/IP de estos 4 accesos para ver qué nubes usan? (s/n): n
¿Deseas exportar el reporte consolidado a un archivo? (s/n): n
```

### 2. Entering a subdomain — choosing the scope

```text
Introduce el dominio a analizar: https://dev.stats.example.com/

[i] Se ha introducido un subdominio: dev.stats.example.com
    Dominio raíz detectado: example.com

¿Qué alcance prefieres analizar?
  1. Dominio raíz completo 'example.com' (Recomendado: audita toda la organización)
  2. Estrictamente el subdominio 'dev.stats.example.com'

Selecciona opción (1-2) [Por defecto: 1]: 2
--- Objetivo fijado: dev.stats.example.com ---
```

### 3. Deep Dig only, then decide on the scan

```text
Selecciona una opción (1-6): 2

============================================================
 DIG PROFUNDO: AUDITORÍA DE INFRAESTRUCTURA DNS (example.com)
============================================================

[+] Registros [MX] (2):
  1 aspmx.l.google.com. 
  5 alt1.aspmx.l.google.com.

[+] Registros [TXT] (3):
  v=spf1 include:_spf.google.com ~all [SPF / Entrega de correo]
  google-site-verification=abc123 [Google Workspace / Cloud]
  atlassian-domain-verification=xyz [Atlassian / Jira]

[+] Política de seguridad DMARC (_dmarc.example.com):
  v=DMARC1; p=reject; rua=mailto:dmarc@example.com [Configurado] [p=reject]

¿Deseas buscar también subdominios y logins ahora? (s/n): n     # back to the menu
```

### 4. Full operation: Deep Dig + scan + cloud map + report

```text
Selecciona una opción (1-6): 3
  ... Deep Dig output ...
  ... engine progress ...

¿Deseas resolver CNAME/IP de estos 8 accesos para ver qué nubes usan? (s/n): s

[*] Resolviendo CNAME e IPs activas para 8 candidatos (vía DoH)...
----------------------------------------------------------------
  [*] login.example.com        [login]: CNAME -> example.okta.com [OKTA SSO] | IP -> 104.18.12.5
  [*] vpn.example.com          [vpn]:   CNAME -> d1.cloudfront.net [AWS CloudFront] | IP -> 18.66.1.10
  [*] auth.example.com         [auth]:  (Sin resolución pública directa)

¿Deseas exportar el reporte consolidado a un archivo? (s/n): s
[+] Reporte completo guardado con éxito en: example.com_arsene_report.txt
```

### 5. Cloud map first (option 4 shortcut)

```text
Selecciona una opción (1-6): 4
[i] Ejecutando primero la búsqueda pasiva para obtener candidatos...
  ... engine progress ...
[*] Resolviendo CNAME e IPs activas para 8 candidatos (vía DoH)...
  ... resolution results ...

--- Objetivo fijado: example.com ---     # back at the menu
```

### 6. Adding custom keywords before scanning

```text
Selecciona una opción (1-6): 5

Palabras clave configuradas (39):
admin, login, portal, ...

Introduce nuevas palabras separadas por comas (o Enter para mantener): payroll, citrix, SAP
[+] Palabras clave actualizadas.

--- Objetivo fijado: example.com ---
Selecciona una opción (1-6): 1       # the scan now also flags payroll / citrix / sap
```

### 7. Exiting without exporting

```text
Selecciona una opción (1-6): 6
Operación finalizada. Au revoir.
```

---

## Terminal Behavior and Exit Codes

| Situation | Exit code |
|-----------|-----------|
| Normal completion (after the export prompt) | `0` |
| Menu option `6` | `0` |
| Invalid / empty target domain | `1` |
| `Ctrl+C` or end of input (`Ctrl+D`) | `130` (prints `Operación cancelada por el usuario`) |

On startup the tool switches stdout to UTF-8 (for accents and `È`) and enables ANSI escape processing on Windows consoles.

---

## Limitations and Troubleshooting

- **Free-tier limits:** the sources are public and may rate-limit or throttle. HackerTarget and AlienVault are the most likely to return nothing under heavy use. Wait and retry.
- **crt.sh slowness:** it is often overloaded; the 10-second timeout means it may occasionally contribute nothing.
- **Passive means incomplete:** only names that appeared in CT logs, passive DNS or scan archives are found. Internal-only or never-certified hosts will not show up.
- **Candidates are leads, not findings:** keyword matching is substring-based and a hostname alone does not prove a login exists. Verify through authorized means.
- **Empty DNS records can be network errors:** the Deep Dig output does not distinguish "no such record" from "query failed".
- **Corporate proxies / blocked DoH:** if `cloudflare-dns.com` is blocked, Deep Dig and CNAME resolution return empty results.

---

## Defensive Applications

- **Shadow IT discovery** — find abandoned staging or pre-production hosts (`stage-admin`, `dev-login`) exposed to the internet.
- **Credential surface management** — map public-facing authentication gateways (Okta, Azure AD, custom login forms) before adversaries do.
- **Certificate hygiene** — see which hostnames appear in public CT logs for your own domains.
- **Mail security verification** — review SPF presence, DMARC enforcement level (`p=reject` vs `p=none`) and the SaaS verification footprint left in TXT records.
- **Attack Surface Management (ASM)** — a quiet, zero-contact first pass for external risk assessments.

---

## Disclaimer

This software is intended for authorized security auditing, defensive asset management and educational purposes. It gathers publicly available data and does not interact directly with the target infrastructure, but you remain responsible for complying with applicable laws, the terms of service of each data source, and your organization's security policies.

---

## License

MIT License. See `LICENSE` for details.
