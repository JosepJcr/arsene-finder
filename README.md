<p align="center">
  <img src="assets/logo.png" alt="Arsène Finder logo" width="220">
</p>

# Arsène Finder

**Attack Surface & Hidden Login Hunter — Passive recon + optional Active enumeration**

![version](https://img.shields.io/badge/version-3.0-blue)
![python](https://img.shields.io/badge/python-3.8%2B-brightgreen)
![license](https://img.shields.io/badge/license-MIT-green)
![dependencies](https://img.shields.io/badge/dependencies-none%20(stdlib)-lightgrey)
![recon](https://img.shields.io/badge/recon-passive%20%2B%20active-purple)

[Features](#features) • [Installation](#installation) • [Quick Start](#quick-start) • [Menu](#main-menu-reference) • [Active modules](#active-modules) • [Examples](#examples) • [Disclaimer](#disclaimer)

---

Arsène Finder started as a purely passive tool and has grown into a complete subdomain and attack-surface workflow with **two clearly separated halves**:

- **Passive half (zero contact).** Queries **6 public sources** in parallel, flags likely **admin panels, SSO portals, VPN gateways and staging environments** with 39 built-in keywords, audits DNS over HTTPS and maps cloud providers, all **without connecting directly to the target**.
- **Active half (real traffic, authorization required).** Dictionary bruteforce, permutations and fuzzing with wildcard filtering, wildcard-zone enumeration, TCP port scanning, and a one-shot full pipeline with automatic report.

Every active module prints a warning before it starts. Like the gentleman thief it is named after, it never knocks on the front door unless you tell it to.

> **Important change:** older versions of this README described the tool as "100% passive". That is **no longer accurate**: options **6, 8, 9 (active/both modes) and 10** send real traffic to resolvers and/or to the target. Options **1 to 5** remain passive. See [Traffic Model](#traffic-model-passive-vs-active).

## Features

### Passive (zero contact)

- **6 Passive Engines**: RapidDNS, CertSpotter, HackerTarget, URLScan, crt.sh and AlienVault OTX, queried in parallel
- **Hidden Login Discovery**: 39 built-in keywords, extendable at runtime
- **Deep Dig DNS Audit**: `NS`, `MX`, `A`, `AAAA`, `CNAME`, `TXT`, `SOA`, `CAA` and DMARC via DNS-over-HTTPS
- **SaaS Fingerprinting**: spots markers for Google Workspace, Microsoft 365, Okta, Atlassian, Proofpoint and more
- **DMARC Policy Highlighting**: color-coded `reject`, `quarantine` and `none`
- **Cloud Mapping**: CNAME / IP resolution with Okta, AWS CloudFront, Azure, Cloudflare and Akamai tags
- **Passive Wildcard Hunting**: wildcard certificates (`*.zone`) from CT logs plus DoH probing of random names
- **Apex Domain Intelligence**: scan the whole organization or only the subdomain you entered

### Active (authorized targets only)

- **Dictionary Bruteforce**: 348-word built-in list or your own wordlist
- **Permutations (altdns-style)**: label insertion, prefix/suffix with and without hyphen, numeric variations and environment swaps (`dev` ⇄ `prod`…) over every known subdomain
- **Template Fuzzing**: `FUZZ` (wordlist) and `NUM` (`0-99` and `00-09`) placeholders, e.g. `api-FUZZ`, `FUZZ.dev`, `app-NUM`
- **Wildcard-Aware Resolution**: random-label probing per zone filters identical answers, so wildcard DNS does not flood the results with false positives
- **Active Wildcard Enumeration**: direct DNS probing plus bruteforce *inside* each wildcard zone, keeping only real records
- **TCP Port Scanning**: top 43 ports, full range or a custom list over the apex, discovered subdomains or a manual host list, with optional service/version detection
- **Full Pipeline (option 8)**: passive + Dig + dictionary + permutations + fuzzing in one confirmed run, with an automatic report
- **Engine Fallbacks**: `dnsx` and `nmap` are used when installed, with built-in pure-Python resolver and socket scanner as automatic fallback

### General

- **Report Export**: plain-text report with run summary, DNS audit, candidates, active findings, wildcard info, open ports and all subdomains
- **Interactive Menu**: no flags to memorize (only `--selftest`)
- **Zero Required Dependencies**: a single file using only the Python standard library
- **Adaptive Terminal Banner**: Braille emblem and gold wordmark that adapt to the terminal width

## Terminal Banner

[![Arsène Finder terminal banner: the logo drawn in Braille characters next to a gold ARSÈNE wordmark](assets/banner.png)](assets/banner.png)

The banner adapts to your terminal:

| Terminal                                                       | Banner shown                                             |
| -------------------------------------------------------------- | -------------------------------------------------------- |
| 104 columns or wider                                           | Emblem and wordmark side by side                         |
| 66 to 103 columns                                              | Emblem stacked above the wordmark                        |
| 54 to 65 columns                                               | Wordmark and info only                                   |
| Under 54 columns, classic Windows console, or `ARSENE_ASCII=1` | Plain ASCII fallback (a one-line title below 62 columns) |

To force the ASCII version: `ARSENE_ASCII=1 python3 arsene-finder.py` (in PowerShell: `$env:ARSENE_ASCII=1`).

> **Language note:** the documentation is in English, while the interactive interface (menus, prompts and messages) is in Spanish. Every menu entry is translated in this README so you can follow along.

> **History:** previously published as `subcat-hunter`. It does **not** bundle or depend on the Subcat tool; see [Optional External Tools](#optional-external-tools).

---

## Table of Contents

- [Traffic Model: Passive vs Active](#traffic-model-passive-vs-active)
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
- [Active Modules](#active-modules)
  - [Active Enumeration (option 6)](#active-enumeration-option-6)
  - [Wildcard Enumeration (option 9)](#wildcard-enumeration-option-9)
  - [Port Scanning (option 10)](#port-scanning-option-10)
  - [Full Pipeline (option 8)](#full-pipeline-option-8)
- [Optional External Tools](#optional-external-tools)
- [Report Export](#report-export)
- [Examples](#examples)
- [Terminal Behavior and Exit Codes](#terminal-behavior-and-exit-codes)
- [Self-test](#self-test)
- [Limitations and Troubleshooting](#limitations-and-troubleshooting)
- [Defensive Applications](#defensive-applications)
- [Disclaimer](#disclaimer)
- [License](#license)

---

## Traffic Model: Passive vs Active

| Option | Module | Who receives traffic from your machine | Class |
| ------ | ------ | --------------------------------------- | ----- |
| 1 | Turbo multi-source scan | The 6 third-party sources | Passive |
| 2 | Deep Dig DNS | Cloudflare DoH only | Passive |
| 3 | Full scan + Deep Dig | Third-party sources + Cloudflare | Passive |
| 4 | Resolve CNAME / IPs | Cloudflare DoH only | Passive |
| 5 | Keywords | Nobody (local) | Local |
| 6 | Active enumeration | Public resolvers (and, through them, the target's nameservers) at high volume | **Active** |
| 8 | Full pipeline | Everything above, plus the active enumeration | **Active** |
| 9 | Wildcard enumeration | Mode 1: sources + Cloudflare. Mode 2 / 3: public resolvers directly | Passive / **Active** |
| 10 | Port scan | **The target's hosts directly** | **Active** |

**Passive modules (1 to 5, and option 9 mode 1).** No direct HTTP/HTTPS connections to the target, no queries from your machine to its authoritative nameservers, public data only (CT logs, passive DNS, scan archives) and DNS-over-HTTPS through Cloudflare (`cloudflare-dns.com`). Your IP only talks to the third-party services and to Cloudflare. Cloudflare's resolver performs recursive lookups on your behalf, so the target's nameservers may see a query coming from Cloudflare, never from you. The third-party sources may log your requests, as any web service does.

**Active modules (6, 8, 9 modes 2 and 3, 10).** DNS bruteforce sends massive volumes of real queries to the resolvers you choose (by default `1.1.1.1`, `8.8.8.8`, `9.9.9.9`, `208.67.222.222`), which in turn reach the target's authoritative servers. Port scanning connects **directly** to the target's IPs. These actions can be logged, rate-limited or flagged as hostile. Use them only on assets you own or are explicitly authorized to test.

---

## Engines (Passive Sources)

The passive engines are exactly these six public services. Arsène Finder queries their public endpoints directly; no external reconnaissance program is needed.

| # | Engine                    | What it provides                            | Endpoint used                                                                      | Timeout |
| - | ------------------------- | ------------------------------------------- | ---------------------------------------------------------------------------------- | ------- |
| 1 | **RapidDNS**              | Large passive DNS dataset                   | `rapiddns.io/subdomain/<domain>?full=1` (HTML, parsed with a regex)                | 9 s     |
| 2 | **CertSpotter** (SSLMate) | Certificate Transparency issuances          | `api.certspotter.com/v1/issuances` with `include_subdomains=true&expand=dns_names` | 9 s     |
| 3 | **HackerTarget**          | Historical DNS host search                  | `api.hackertarget.com/hostsearch/?q=<domain>` (CSV lines)                          | 8 s     |
| 4 | **URLScan.io**            | Public web-scan archive (up to 100 results) | `urlscan.io/api/v1/search/?q=domain:<domain>&size=100`                             | 9 s     |
| 5 | **crt.sh**                | Sectigo CT log archive                      | `crt.sh/?q=%25.<domain>&output=json`                                               | 10 s    |
| 6 | **AlienVault OTX**        | Passive DNS indicator records               | `otx.alienvault.com/api/v1/indicators/domain/<domain>/passive_dns`                 | 7 s     |

How the engines behave:

- All six run **concurrently**; total time is roughly that of the slowest engine, not the sum.
- Every result is **normalized**: wildcards (`*.`), protocols, paths and ports are stripped, and a name is kept only if it ends with `.<target>` and is longer than the target itself (so the apex domain is never listed as a subdomain).
- Results from all engines are **merged and de-duplicated** into one set of unique subdomains.
- An engine that times out, is rate-limited or is down is reported as `Sin resultados o temporalmente inaccesible` (no results or temporarily unreachable) and does not stop the others.

---

## Requirements

**Required**

- **Python 3.8+**
- Internet access to the six sources and to `cloudflare-dns.com`
- No third-party Python packages (standard library only)
- A terminal with ANSI color support (Linux, macOS, WSL, Windows Terminal, PowerShell; ANSI is auto-enabled on Windows)

**Optional** (the tool works without them, falling back to built-in code)

| Binary | Used by | Without it |
| ------ | ------- | ---------- |
| [`dnsx`](https://github.com/projectdiscovery/dnsx) | Active resolution (options 6, 8, 9) with native wildcard filtering | Built-in UDP resolver is used for each batch |
| `nmap` | Port scan (option 10), including `-sV` version detection | Built-in TCP socket scanner (no version detection) |
| `subcat` | Extra passive source inside the full pipeline (option 8) | Skipped with a notice |

---

## Installation

```
git clone https://github.com/JosepJcr/arsene-finder
cd arsene-finder
chmod +x arsene-finder.py
```

Optional engines:

```
go install -v github.com/projectdiscovery/dnsx/cmd/dnsx@latest
sudo apt install nmap        # or https://nmap.org/download
```

---

## Quick Start

```
python3 arsene-finder.py
# or, after chmod +x
./arsene-finder.py
```

The tool is fully interactive: enter a target, pick a menu option, and follow the prompts. The only command-line flag is `--selftest` (see [Self-test](#self-test)).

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
  ┌──────────────────── Main menu (loop) ─────────────────────┐
  │  1  Turbo scan ───────────────┐                            │
  │  2  Deep Dig ──► scan too? ───┤ yes                        │
  │  3  Full scan + Deep Dig ─────┤                            │
  │  4  Resolve CNAME/IP ──► back to menu                      │
  │  5  Keywords ──────────► back to menu                      │
  │  6  Active enumeration ───────┤                            │
  │  7  Exit ──► ends (or results screen if data is unsaved)   │
  │  8  Full pipeline ────────────┤ (auto-saves the report)    │
  │  9  Wildcard enumeration ──► back to menu                  │
  │ 10  Port scan ────────────────┤                            │
  └───────────────────────────────┼────────────────────────────┘
                                  ▼
                   Candidate list (keyword matches)
                                  ▼
                Resolve CNAME/IP of candidates? (s/n)
                                  ▼
                      Export report? (s/n)
```

Options **1**, **3**, **6**, **8**, **10** and **2 → "yes"** end the menu loop and lead to the results screen. Options **4**, **5** and **9**, an invalid choice, and **2 → "no"** return to the menu. Option **8** saves the report automatically, so the export question is skipped.

---

## Target Input and Scope Selection

**Prompt:** `Introduce el dominio a analizar` (enter the domain to analyze)

The input is cleaned automatically, so all of these are accepted:

| You type                               | Used as             |
| -------------------------------------- | ------------------- |
| `example.com`                          | `example.com`       |
| `HTTPS://Stats.Example.com:8443/login` | `stats.example.com` |
| ` dev.example.co.uk`                   | `dev.example.co.uk` |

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

| Choice                                    | Result                                                                  |
| ----------------------------------------- | ----------------------------------------------------------------------- |
| `1` or Enter (or anything other than `2`) | Target becomes the **apex**: whole organization                         |
| `2`                                       | Target stays the **exact subdomain**: only hosts under it are reported  |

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
  6. Enumeración ACTIVA (Diccionario + Permutaciones + Fuzzing)
  7. Salir
  8. PIPELINE COMPLETO (subcat opcional + pasivo + Dig + activa + informe automático)
  9. Enumeración WILDCARD (pasiva o activa: certificados *., sondeo y bruteforce filtrado)
 10. Escaneo de PUERTOS (top / completo / específico, dominio y subdominios)
```

| Option | English meaning | Class | What it does | After it finishes |
| ------ | --------------- | ----- | ------------ | ----------------- |
| **1**  | Turbo Multi-Source Scan | Passive | Runs the 6 engines in parallel, merges results, filters by keywords. | Results screen. |
| **2**  | Deep Dig DNS | Passive | Runs the full DoH DNS audit, then asks `¿Deseas buscar también subdominios y logins ahora? (s/n)`. | `s`/`si`/`sí`/`y`/`yes` → runs the scan and goes to results. Anything else → back to the menu. |
| **3**  | Full Scan + Deep Dig | Passive | Deep Dig first, then the multi-source scan, then keyword filtering. | Results screen. |
| **4**  | Resolve CNAME / IPs | Passive | Resolves CNAME and A records of the candidate logins and tags the cloud provider. If no candidates exist yet, it **first runs the passive scan**. | Back to the menu. |
| **5**  | View / Add keywords | Local | Prints the active keyword list and lets you append more (comma-separated, Enter keeps the list). | Back to the menu. |
| **6**  | Active Enumeration | **Active** | Dictionary, permutations and/or fuzzing with wildcard filtering. If nothing has been discovered yet, offers to run the passive scan first to get permutation seeds. See [details](#active-enumeration-option-6). | Results screen (new hosts are merged into the candidate analysis). |
| **7**  | Exit | n/a | If there are unsaved results (subdomains, DNS audit, wildcard or port data) it goes to the results/export screen; otherwise it prints `Operación finalizada. Au revoir.` and quits. | Results screen or program ends. |
| **8**  | Full Pipeline | **Active** | Non-interactive end-to-end run after an explicit authorization confirmation. See [details](#full-pipeline-option-8). | Results screen, report already saved automatically. |
| **9**  | Wildcard Enumeration | Passive / **Active** | Finds wildcard DNS zones passively, actively, or both. See [details](#wildcard-enumeration-option-9). | Back to the menu (findings are merged into the session). |
| **10** | Port Scan | **Active** | TCP port scan of the apex, discovered subdomains or a manual host list. If no subdomains are known, offers to run the passive scan first. See [details](#port-scanning-option-10). | Results screen. |

Any other input prints `Opción inválida. Elige un número del 1 al 10.` and redisplays the menu.

Practical notes:

- Because options 1/3/6/8/10 and 2→yes end the menu loop, **adjust keywords (option 5) before scanning**. Keywords are applied at scan time; they are not re-applied to results already collected.
- Using **option 4 first** is a handy shortcut when you only want the cloud map: it scans, resolves and returns you to the menu.
- **Chaining works.** Run option 9 (wildcard) first and its findings are carried into the session; run option 1 or 6 afterwards and the final results screen and report include everything collected so far.
- Option 7 no longer throws away unsaved data: if anything was collected, it takes you to the export prompt.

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

Finally, always (except after option 8, which auto-saves):

`¿Deseas exportar el reporte consolidado a un archivo? (s/n)`

Accepted "yes" answers everywhere: `s`, `si`, `sí`, `y`, `yes` (case-insensitive). Any other answer counts as "no", except in the questions marked `[s]`, where pressing Enter means yes.

---

## Deep Dig (DNS Audit)

Deep Dig (`Dig Profundo`) audits the DNS footprint of the target through Cloudflare's DoH endpoint, with a 5-second timeout per query.

### Records queried

| Record                    | Why it matters                                                                            |
| ------------------------- | ----------------------------------------------------------------------------------------- |
| `NS`                      | Authoritative nameservers: reveals DNS provider (Route 53, Cloudflare, Azure DNS...).     |
| `MX`                      | Mail exchangers: reveals mail platform (Google Workspace, Microsoft 365, Proofpoint...).  |
| `A`                       | IPv4 addresses of the apex.                                                               |
| `AAAA`                    | IPv6 addresses of the apex.                                                               |
| `CNAME`                   | Alias at the queried name, if any.                                                        |
| `TXT`                     | SPF and third-party domain-verification tokens.                                           |
| `SOA`                     | Zone authority and serial.                                                                |
| `CAA`                     | Which certificate authorities may issue certificates.                                     |
| `_dmarc.<domain>` (`TXT`) | DMARC policy for the domain.                                                              |

Types with no answer are shown as `(No configurado o privado)`. A network failure is displayed the same way as an empty record, so an unexpectedly empty result is worth re-running.

### SaaS fingerprinting

Each returned record is scanned for known markers. The **first match wins**, in this order:

| Marker in record (case-insensitive) | Tag shown                                         |
| ----------------------------------- | ------------------------------------------------- |
| `v=spf1`                            | `[SPF / Entrega de correo]` (SPF / mail delivery) |
| `docusign`                          | `[DocuSign Cloud]`                                |
| `google`                            | `[Google Workspace / Cloud]`                      |
| `ms=` or `office`                   | `[Microsoft 365 / Azure]`                         |
| `atlassian`                         | `[Atlassian / Jira]`                              |
| `okta`                              | `[Okta Identity SSO]`                             |
| `zoom`                              | `[Zoom Enterprise]`                               |
| `proofpoint`                        | `[Proofpoint]`                                    |
| `zendesk`                           | `[Zendesk]`                                       |

### DMARC policy

The `_dmarc` record is printed with `[Configurado]` plus a colored policy tag taken from the `p=` value:

| Policy         | Meaning                         | Color  |
| -------------- | ------------------------------- | ------ |
| `p=reject`     | Spoofed mail is rejected        | Green  |
| `p=quarantine` | Spoofed mail goes to spam       | Yellow |
| `p=none`       | Monitoring only, no enforcement | Red    |

If no record exists: `[!] No se detectó registro DMARC público`.

---

## Keyword Classification

Every discovered hostname (passive **and** active) is checked against a keyword list to flag likely logins, admin panels and sensitive environments.

### Built-in keywords (39)

```
admin, login, portal, auth, sso, panel, access, vpn, gateway, dashboard,
intranet, corp, internal, dev, stage, staging, test, qa, cpanel, webmail,
secure, remote, idp, saml, oauth, identity, keycloak, okta, manage, control,
jira, confluence, jenkins, grafana, kibana, vault, git, gitlab, api-dev
```

### Matching rules

1. The **first label** (prefix) of the hostname is checked first, e.g. `admin` in `admin-portal.example.com`.
2. If nothing matches, the **hostname without the target domain** is checked. The apex itself is excluded, so a target such as `digital.com` does not match `git` on every one of its subdomains.
3. Matching is a **case-insensitive substring** test, and the tag shown is the **first keyword in list order** that matches.

Because matching is by substring, short keywords can still produce false positives on the labels themselves (e.g. `dev` in `device`, `test` in `latest`). Treat the output as candidates to review, not confirmed findings.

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

| Marker in CNAME             | Tag                |
| --------------------------- | ------------------ |
| `okta`                      | `[OKTA SSO]`       |
| `cloudfront` or `aws`       | `[AWS CloudFront]` |
| `azure` or `trafficmanager` | `[Azure]`          |
| `cloudflare`                | `[Cloudflare]`     |
| `akamai` or `edgekey`       | `[Akamai Edge]`    |

This can be launched from menu option **4** at any time, or from the results screen after a scan.

---

## Active Modules

> **Authorization required.** Every module in this section prints a red `[ AVISO ]` banner before it starts. Run them only against domains you own or have written permission to test. You are responsible for the traffic you generate.

### Active Enumeration (option 6)

Finds subdomains that **no passive source knows about** by guessing them and checking which ones resolve.

```
 1. Diccionario (bruteforce de subdominios)
 2. Permutaciones (sobre subdominios conocidos / hallados)
 3. Fuzzing con plantilla (FUZZ / NUM)
 4. Todo (1 + 2 + 3)

Selecciona técnica (1-4) [4]:
```

| Choice | Technique | What it does |
| ------ | --------- | ------------ |
| `1` | Dictionary | Tries `<word>.<domain>` for every word of the wordlist (348 built-in words, or your own file). |
| `2` | Permutations | Generates variations of every known subdomain (passive results plus anything found by the dictionary step) and tests them. |
| `3` | Template fuzzing | Expands a template you type, using `FUZZ` and/or `NUM`. |
| `4` | All | Runs 1, then 2 (seeded with what 1 found), then 3. Default when you just press Enter. |

**Prompts you will see**

| Prompt | Default | Notes |
| ------ | ------- | ----- |
| Custom wordlist path | built-in (348 words) | One word per line; shown for techniques 1, 3 and 4. |
| Concurrent threads | `100` | Range 1 to 500. |
| DNS resolvers (IPv4, comma-separated) | `1.1.1.1, 8.8.8.8, 9.9.9.9, 208.67.222.222` | Invalid entries are ignored; IPv6 is not supported. |
| Max permutations to test | up to `100000` | Shortest candidates are tried first. |
| Fuzz template | skip | `.<domain>` is appended if missing. |

**Permutation strategies** (applied to every seed, with 33 built-in permutation words such as `dev`, `staging`, `uat`, `prod`, `admin`, `api`, `vpn`, `auth`):

1. Insert a new label at every position.
2. Prefix / suffix with and without a hyphen (`dev-app`, `app-dev`, `devapp`, `appdev`).
3. Numeric variations: `app01` → `app00`…`app04`; labels without a number get `1` to `3`, `-1` to `-3` and `01` to `03`.
4. Environment-token swaps: `dev-app` → `prod-app`, `stage-app`, `qa-app`, etc.

**Template examples**

| Template | Expands to |
| -------- | ---------- |
| `api-FUZZ` | `api-admin.example.com`, `api-dev.example.com`, … |
| `FUZZ.dev` | `admin.dev.example.com`, `vpn.dev.example.com`, … |
| `app-NUM` | `app-0` … `app-99`, `app-00` … `app-09` |
| `FUZZ-NUM.internal` | every word combined with every number under `internal.<domain>` |

**Wildcard handling.** Before testing, the tool probes three random 14-character labels per zone. If the zone answers for names that cannot exist, answers identical to that wildcard are discarded, so only real records are reported. With `dnsx`, its native wildcard filter (`-wd`) is used as well.

**Engine.** With `dnsx` installed, resolution is delegated to it. Without it the tool says so, prints the install command and uses its built-in UDP resolver automatically.

Hits are printed live with their IPs and CNAMEs and are merged into the keyword analysis and the report, grouped by technique.

### Wildcard Enumeration (option 9)

Hunts for wildcard DNS (`*.zone`), which hides real hosts behind catch-all answers and often marks dynamic or tenant-style infrastructure.

```
 1. Pasivo (certificados wildcard + sondeo via DoH Cloudflare)
 2. Activo (DNS directo + bruteforce dentro de cada zona wildcard)
 3. Ambos

Modo (1-3) [3]:
```

| Mode | What it does | Traffic |
| ---- | ------------ | ------- |
| `1` Passive | Lists wildcard certificates (`*.zone`) found in crt.sh and CertSpotter, then probes the apex, the parent zones of known subdomains and the certificate zones with random names through Cloudflare DoH. | Passive |
| `2` Active | Same probing with direct DNS against your chosen resolvers, then bruteforces the wordlist **inside every wildcard zone found** (or the apex if none), keeping only answers that differ from the wildcard. Asks for resolvers, custom wordlist and threads. | **Active** |
| `3` Both | Passive discovery first, then the active phase on the union of zones. Default when you press Enter. | **Active** |

Output markers: `[CERT] *.zone` (wildcard certificate), `[WILDCARD] *.zone -> <targets>` (the zone answers random names), or a notice that no zone answers random names. Real records found in active mode are merged into the session (and into the report) with source `Wildcard`.

### Port Scanning (option 10)

```
 1. Solo example.com
 2. example.com + 147 subdominios descubiertos
 3. Lista manual de hosts

Objetivos (1-3) [1]:
```

| Prompt | Default | Notes |
| ------ | ------- | ----- |
| Targets | `1` | Apex only, apex plus all discovered subdomains, or a manual comma-separated host list. |
| Ports | `top` | `top` = 43 common ports (FTP, SSH, SMTP, HTTP/S, SMB, databases, admin panels, alt-HTTP…), `full` = 1-65535, or a list/range such as `22,80,8000-8100`. |
| Service detection (`-sV`) | `s` | Only asked when `nmap` is installed. Slower but identifies service and version. |
| Threads per host | `400` | Only asked when the built-in scanner is used (range 1 to 2000). |

How it works:

- Hosts are resolved to **IPv4** and **grouped by IP**, so a machine that serves ten subdomains is scanned once. Hosts without IPv4 are skipped with a notice.
- With `nmap`: `-sS` when running as root, otherwise `-sT`, plus `-Pn -n --open -T4`, parsed from XML. If `nmap` fails for an IP, the built-in scanner takes over for that IP.
- Without `nmap`: a multi-threaded TCP connect scanner (0.7 s timeout) that reports open ports with a well-known service name.
- `Ctrl+C` during the scan keeps the partial results.
- Results are printed as `[OPEN] ip:port service` and written to the report.

Port scanning connects **directly to the target's IP space**. Make sure it is in scope.

### Full Pipeline (option 8)

A single run that chains everything, with a mandatory authorization check first:

```
[ AVISO ] El pipeline completo incluye enumeración ACTIVA (tráfico DNS masivo contra example.com).
          Continúa solo si tienes autorización expresa sobre este dominio.
Escribe el dominio 'example.com' para confirmar autorización:
```

If what you type does not match the domain exactly, the pipeline is cancelled and you return to the menu. After confirmation it runs without further questions:

1. `subcat` as an extra source, **only if it is installed**; skipped with a notice otherwise
2. The 6 passive engines
3. Deep Dig DNS audit
4. Dictionary bruteforce (built-in wordlist, 100 threads, default resolvers)
5. Permutations over everything found so far (up to 100,000)
6. Fuzzing with the default templates `api-FUZZ` and `FUZZ.dev`
7. Keyword analysis and **automatic report** (`<target>_arsene_report.txt`)

The pipeline does **not** include wildcard enumeration (option 9) or port scanning (option 10); run those separately before or after.

---

## Optional External Tools

Arsène Finder is a single standard-library script and runs fully without any of these. When present, they are used automatically:

| Tool | Role | Where it is used |
| ---- | ---- | ---------------- |
| `dnsx` (ProjectDiscovery) | Fast DNS resolution with native wildcard filtering | Options 6, 8 and 9 (active modes) |
| `nmap` | SYN/connect scan and service/version detection | Option 10 |
| `subcat` ([duty1g/subcat](https://github.com/duty1g/subcat)) | Additional passive source | Option 8 only |

> **Relationship to Subcat:** the tool does not bundle Subcat, does not require it and is not affiliated with its authors. If the `subcat` binary happens to be on your `PATH`, the full pipeline will run it as one extra source and list its findings separately in the report. The six built-in passive engines are independent of it.

---

## Report Export

When you answer yes to `¿Deseas exportar el reporte consolidado a un archivo? (s/n)` (or after option 8, automatically), a UTF-8 text file is written to the **current working directory**:

```
<target>_arsene_report.txt
```

Structure (sections appear only if the corresponding module ran):

```
============================================================
   ARSÈNE FINDER - PASSIVE + ACTIVE RECON REPORT: example.com
   Auditor: josep | Fecha: 2026-12-01 18:30:16
============================================================

[+] RESUMEN DE EJECUCIÓN (validación de técnicas):
  - Diccionario    motor: dnsx   candidatos: 348  hallazgos: 12  filtrados wildcard: 0  tiempo: 4.2s

[+] SUBCAT (herramienta externa) - SUBDOMINIOS (n):          <- option 8, only if subcat is installed
[+] AUDITORÍA DNS PROFUNDA (DoH):
  [A]:
     -> 93.184.216.34
[+] CANDIDATOS A PANELES / LOGINS / INTERFACES (8):
  - login.example.com  (tag: login)

[+] ENUMERACIÓN ACTIVA - SUBDOMINIOS NUEVOS (12):
  --- Diccionario (7) ---
  - vpn.example.com  IP: 203.0.113.10  CNAME: -
  --- Permutaciones / Fuzzing / Wildcard ---

[+] WILDCARD DNS (modo ambos):
  - certificado: *.apps.example.com
  - activo: *.apps.example.com -> lb.example.net

[+] ESCANEO DE PUERTOS (3 IPs):
  - 203.0.113.10 (vpn.example.com) [motor: nmap]
       443/tcp  https nginx 1.25

[+] TODOS LOS SUBDOMINIOS DESCUBIERTOS (147):
  - api.example.com
```

- Only record types that returned data are written in the DNS section.
- Active findings are grouped by technique (`Diccionario`, `Permutaciones`, `Fuzzing`, `Wildcard`).
- The auditor name is the current system user (`USER` / `USERNAME` / `getpass`, falling back to `auditor`).
- An existing file with the same name is overwritten.

---

## Examples

> The interface text is Spanish; English glosses are given in comments.

### 1. Quick passive scan of an organization

```
$ python3 arsene-finder.py
Introduce el dominio a analizar (ej: stats.wnba.com o ejemplo.com): example.com

--- Objetivo fijado: example.com ---
Selecciona una opción (1-10): 1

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

### 2. Entering a subdomain and choosing the scope

```
Introduce el dominio a analizar: https://dev.stats.example.com/

[i] Se ha introducido un subdominio: dev.stats.example.com
    Dominio raíz detectado: example.com

Selecciona opción (1-2) [Por defecto: 1]: 2
--- Objetivo fijado: dev.stats.example.com ---
```

### 3. Deep Dig only, then decide on the scan

```
Selecciona una opción (1-10): 2
  ... DNS audit output ...
¿Deseas buscar también subdominios y logins ahora? (s/n): n     # back to the menu
```

### 4. Passive scan + Deep Dig + cloud map + report

```
Selecciona una opción (1-10): 3
  ... Deep Dig output + engine progress ...
¿Deseas resolver CNAME/IP de estos 8 accesos para ver qué nubes usan? (s/n): s

  [*] login.example.com   [login]: CNAME -> example.okta.com [OKTA SSO] | IP -> 104.18.12.5
  [*] vpn.example.com     [vpn]:   CNAME -> d1.cloudfront.net [AWS CloudFront] | IP -> 18.66.1.10

¿Deseas exportar el reporte consolidado a un archivo? (s/n): s
[+] Reporte completo guardado con éxito en: example.com_arsene_report.txt
```

### 5. Active enumeration seeded by the passive scan

```
Selecciona una opción (1-10): 6
[ AVISO ] Esta sección es ACTIVA: genera tráfico DNS real y masivo ...
¿Ejecutar antes el escaneo pasivo para obtener semillas de permutación? (s/n) [s]: s
  ... passive scan ...
Selecciona técnica (1-4) [4]: 4
Ruta a diccionario propio (Enter = integrado, 348 palabras):
Hilos concurrentes [100]:
Resolvers DNS (IPv4, separados por comas; Enter = 1.1.1.1, ...):
  ... live hits ...
[+] Enumeración activa: 12 subdominios nuevos.
```

### 6. Wildcard hunt, then port scan of what was found

```
Selecciona una opción (1-10): 9
Modo (1-3) [3]: 3
  [CERT] *.apps.example.com
  [WILDCARD] *.apps.example.com -> lb.example.net
  ... bruteforce filtered against the wildcard ...

Selecciona una opción (1-10): 10
Objetivos (1-3) [1]: 2
Puertos: top (43) | full (1-65535) | lista 22,80,8000-8100 [top]: top
  [OPEN] 203.0.113.10:443  https nginx 1.25
```

### 7. Full pipeline with automatic report

```
Selecciona una opción (1-10): 8
Escribe el dominio 'example.com' para confirmar autorización: example.com
  ... passive + Dig + dictionary + permutations + fuzzing ...
[+] Reporte completo guardado con éxito en: example.com_arsene_report.txt
```

### 8. Adding custom keywords before scanning

```
Selecciona una opción (1-10): 5
Introduce nuevas palabras separadas por comas (o Enter para mantener): payroll, citrix, SAP
[+] Palabras clave actualizadas.

Selecciona una opción (1-10): 1       # the scan now also flags payroll / citrix / sap
```

---

## Terminal Behavior and Exit Codes

| Situation                                              | Exit code                                           |
| ------------------------------------------------------ | --------------------------------------------------- |
| Normal completion (after the export prompt / pipeline) | `0`                                                 |
| Menu option `7` with nothing collected                 | `0`                                                 |
| Invalid / empty target domain                          | `1`                                                 |
| `Ctrl+C` or end of input (`Ctrl+D`)                    | `130` (prints `Operación cancelada por el usuario`) |

`Ctrl+C` inside a port scan or an active resolution batch stops that module and keeps the partial results; pressing it at a menu prompt exits the program.

On startup the tool switches stdout to UTF-8 (for accents and `È`) and enables ANSI escape processing on Windows consoles.

---

## Self-test

```
python3 arsene-finder.py --selftest
```

Runs offline checks on port parsing, the local TCP scanner (against a throwaway local socket), nmap range formatting and XML parsing, keyword filtering, hostname validation and the banner at several terminal widths. If `nmap` is installed it also runs a real scan against localhost. It prints `selftest OK` on success.

---

## Limitations and Troubleshooting

- **Free-tier limits:** the passive sources may rate-limit or throttle. HackerTarget and AlienVault are the most likely to return nothing under heavy use. Wait and retry.
- **crt.sh slowness:** it is often overloaded; the 10-second timeout means it may occasionally contribute nothing.
- **Passive means incomplete:** only names that appeared in CT logs, passive DNS or scan archives are found. That gap is exactly what the active modules are for.
- **Active scans are loud:** large dictionaries and permutation sets generate heavy DNS traffic. Public resolvers may rate-limit you; lower the thread count or use your own resolvers.
- **Wildcard zones:** names that only exist as wildcard answers are filtered out by design. If a zone legitimately answers for everything, only records that differ from the wildcard are reported.
- **Permutation explosion:** every seed multiplies candidates. Use the cap prompt (shortest candidates first) to bound the run.
- **Candidates are leads, not findings:** keyword matching is substring-based and a hostname alone does not prove a login exists. Verify through authorized means.
- **Empty DNS records can be network errors:** the Deep Dig output does not distinguish "no such record" from "query failed".
- **Corporate proxies / blocked DoH:** if `cloudflare-dns.com` is blocked, Deep Dig and CNAME resolution return empty results.
- **Port scan scope:** IPv4 only; the built-in scanner does a plain TCP connect and cannot identify service versions. Install `nmap` for that.

---

## Defensive Applications

- **Shadow IT discovery**: find abandoned staging or pre-production hosts (`stage-admin`, `dev-login`) exposed to the internet.
- **Credential surface management**: map public-facing authentication gateways (Okta, Azure AD, custom login forms) before adversaries do.
- **Certificate hygiene**: see which hostnames and wildcard certificates appear in public CT logs for your own domains.
- **Mail security verification**: review SPF presence, DMARC enforcement level (`p=reject` vs `p=none`) and the SaaS verification footprint left in TXT records.
- **Attack Surface Management (ASM)**: start with the quiet, zero-contact passive pass, then use the active modules to verify what your own perimeter really exposes (forgotten hosts, wildcard zones, unexpected open ports).
- **Pre-engagement recon**: build the asset inventory for an authorized penetration test or red-team exercise.

---

## Disclaimer

This software is intended for authorized security auditing, defensive asset management and educational purposes.

The **passive** modules gather publicly available data and do not interact directly with the target infrastructure. The **active** modules (enumeration, wildcard bruteforce, port scanning and the full pipeline) generate real network traffic toward DNS resolvers and, in the case of port scanning, directly toward the target. Use them **only** on systems you own or for which you hold explicit written authorization. You remain responsible for complying with applicable laws, the terms of service of each data source and resolver, and your organization's security policies. The authors accept no liability for misuse.

---

## License

MIT License. See `LICENSE` for details.
