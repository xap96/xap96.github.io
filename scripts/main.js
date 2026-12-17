/**
 * consult.by-adrian.de — Client-Side UI & Inquiry Briefing Builder
 * Zero cookies, zero external tracking, accessible DOM interactions.
 */

(function () {
  "use strict";

  const CONTACT_EMAIL = "kontakt@by-adrian.de";

  // 1. Mobile Navigation Toggle
  const navToggle = document.getElementById("nav-toggle");
  const siteNav = document.getElementById("site-nav");

  if (navToggle && siteNav) {
    navToggle.addEventListener("click", () => {
      const isOpen = siteNav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
      navToggle.setAttribute(
        "aria-label",
        isOpen ? "Navigation schließen" : "Navigation öffnen"
      );
    });

    siteNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        if (siteNav.classList.contains("is-open")) {
          siteNav.classList.remove("is-open");
          navToggle.setAttribute("aria-expanded", "false");
          navToggle.setAttribute("aria-label", "Navigation öffnen");
        }
      });
    });
  }

  // 2. Inquiry Form & Live Briefing Preview
  const form = document.getElementById("inquiry-form");
  const nameInput = document.getElementById("input-name");
  const companyInput = document.getElementById("input-company");
  const emailInput = document.getElementById("input-email");
  const pillarSelect = document.getElementById("select-pillar");
  const packageSelect = document.getElementById("select-package");
  const messageInput = document.getElementById("input-message");
  const previewEl = document.getElementById("briefing-preview");
  const copyBtn = document.getElementById("btn-copy-briefing");
  const statusEl = document.getElementById("form-status");

  function buildBriefingText() {
    const senderName = (nameInput?.value || "").trim() || "[Ihr Name]";
    const company = (companyInput?.value || "").trim() || "[Unternehmen / Team]";
    const email = (emailInput?.value || "").trim() || "[E-Mail-Adresse]";
    const pillar = pillarSelect?.value || "Automatisierung & KI-Workflows";
    const pkg = packageSelect?.value || "Individuelle Beratung / Scoping";
    const details =
      (messageInput?.value || "").trim() ||
      "[Kurze Beschreibung von Ausgangslage, Zielsystemen und gewünschtem Zeitrahmen]";

    return [
      "B2B-PROJEKTANFRAGE — consult.by-adrian.de",
      "----------------------------------------",
      `Ansprechpartner: ${senderName}`,
      `Unternehmen:     ${company}`,
      `Antwort-E-Mail:  ${email}`,
      `Leistungsbereich:${" "}${pillar}`,
      `Gewähltes Paket: ${pkg}`,
      "",
      "Kurzbeschreibung / Zielsetzung:",
      details,
      "",
      "Hinweis: Unverbindliche B2B-Erstanfrage (Rechnungsstellung gemäß § 19 UStG ohne Umsatzsteuerausweis).",
    ].join("\n");
  }

  function updatePreview() {
    if (previewEl) {
      previewEl.textContent = buildBriefingText();
    }
  }

  function showStatus(message, type) {
    if (!statusEl) return;
    statusEl.textContent = message;
    statusEl.className = `form-status is-visible form-status--${type}`;
  }

  // Package quick-select buttons
  document.querySelectorAll("[data-select-package]").forEach((button) => {
    button.addEventListener("click", () => {
      const targetPackage = button.getAttribute("data-select-package");
      const targetPillar = button.getAttribute("data-select-pillar");

      if (packageSelect && targetPackage) {
        packageSelect.value = targetPackage;
      }
      if (pillarSelect && targetPillar) {
        pillarSelect.value = targetPillar;
      }
      updatePreview();

      const contactSection = document.getElementById("kontakt");
      if (contactSection) {
        contactSection.scrollIntoView({ behavior: "smooth" });
      }
      if (nameInput) {
        setTimeout(() => nameInput.focus({ preventScroll: true }), 250);
      }
    });
  });

  if (form) {
    [nameInput, companyInput, emailInput, pillarSelect, packageSelect, messageInput].forEach(
      (field) => {
        if (field) {
          field.addEventListener("input", updatePreview);
          field.addEventListener("change", updatePreview);
        }
      }
    );
    updatePreview();

    form.addEventListener("submit", (event) => {
      event.preventDefault();

      const senderName = (nameInput?.value || "").trim();
      const email = (emailInput?.value || "").trim();
      const details = (messageInput?.value || "").trim();

      if (!senderName || !email || !details) {
        showStatus(
          "Bitte füllen Sie mindestens Ihren Namen, eine gültige E-Mail-Adresse und eine kurze Projektbeschreibung aus.",
          "error"
        );
        return;
      }

      const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailPattern.test(email)) {
        showStatus("Bitte geben Sie eine gültige geschäftliche E-Mail-Adresse ein.", "error");
        emailInput?.focus();
        return;
      }

      const subject = encodeURIComponent(
        `[Anfrage] ${packageSelect?.value || "Beratung"} — ${
          (companyInput?.value || "").trim() || senderName
        }`
      );
      const body = encodeURIComponent(buildBriefingText());

      showStatus(
        "Briefing validiert. Ihr E-Mail-Programm wird geöffnet — alternativ können Sie die Zusammenfassung rechts direkt kopieren.",
        "ok"
      );
      window.location.href = `mailto:${CONTACT_EMAIL}?subject=${subject}&body=${body}`;
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      const text = buildBriefingText();
      try {
        await navigator.clipboard.writeText(text);
        showStatus("Briefing-Zusammenfassung in die Zwischenablage kopiert.", "ok");
      } catch {
        showStatus(
          "Kopieren nicht automatisch möglich. Bitte markieren und kopieren Sie den Text im Vorschaufeld manuell.",
          "error"
        );
      }
    });
  }
})();
