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

## Rollout-Schritte (AWS + DNS + Revolut Pro)

1. **Impressumsdaten ergänzen:** Alle `TODO_IMPRESSUM_*`-Platzhalter in `impressum.html` und `datenschutz.html` durch reale Angaben ersetzen und lokal prüfen (`python3 tests/verify_site.py --strict-imprint`).
2. **AWS Step 1 (Tier-2-Freigabe vorausgesetzt):**
   ```bash
   cd infra
   terraform init
   terraform apply -var="enable_custom_domain=false"
   ```
   *(Falls der OIDC-Provider `token.actions.githubusercontent.com` in diesem AWS-Konto noch nicht existiert, `-var="create_github_oidc_provider=true"` ergänzen.)*
3. **DNS-Einträge bei `by-adrian.de` setzen:**
   - ACM-Validierungs-`CNAME` aus `terraform output acm_dns_validation_records` anlegen.
   - Subdomain-`CNAME` `consult` auf den Wert von `terraform output cloudfront_domain_name` setzen.
4. **AWS Step 2 (Custom Domain aktivieren):**
   ```bash
   terraform apply -var="enable_custom_domain=true"
   ```
5. **GitHub Repository Variables setzen (`Settings > Secrets and variables > Actions > Variables`):**
   - `AWS_DEPLOY_ROLE_ARN` = `terraform output -raw github_deploy_role_arn`
   - `S3_BUCKET_NAME` = `terraform output -raw s3_bucket_name`
   - `CLOUDFRONT_DISTRIBUTION_ID` = `terraform output -raw cloudfront_distribution_id`
6. **Revolut Pro einreichen:** `https://consult.by-adrian.de/` als Geschäfts-URL hinterlegen.
