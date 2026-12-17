# consult.by-adrian.de (`xap96/consult-page`)

Statische B2B-Beratungs- und Dienstleistungs-Website für **Automatisierung & KI**, **Cloud-Architektur & FinOps**, **Cyber Security & AI-Guardrails**, **EU AI Act & NIS2 Technical Readiness** sowie **CI/CD & Architektur-Reviews** — vorbereitet für die **Revolut Pro Freischaltung** in Deutschland und gehostet auf **AWS (Private S3 `eu-central-1` + CloudFront OAC + ACM TLS)**.

## Projektstruktur

- `index.html`, `impressum.html`, `datenschutz.html`, `rechtliches.html` — Semantisches HTML5, § 5 DDG & § 19 UStG Konformität, 0 Cookies, 0 externe Tracker
- `styles/main.css` — Vanilla CSS Design-System mit lokal eingebundenen `.woff2`-Fonts
- `scripts/main.js` — Mobile-Navigation, Paket-Vorauswahl und strukturierter `mailto:`-Anfrage-Builder
- `infra/` — Terraform IaC (Private S3 Bucket `eu-central-1`, CloudFront OAC, CloudFront Function für Security-Headers/Clean-URLs, `us-east-1` ACM-Zertifikat, Keyless GitHub OIDC Role)
- `tests/verify_site.py` — Deterministische Prüfsuite (HTML, SEO, CSP, lokale Fonts, interne Links)
- `.github/workflows/deploy-aws.yml` — CI/CD mit automatischer Qualitätsprüfung und Keyless OIDC Sync

## Lokale Verifikation

```bash
python3 tests/verify_site.py
python3 -m http.server 8080
```
