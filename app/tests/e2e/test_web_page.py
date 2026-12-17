"""Tests de bout en bout : un robot utilise la page comme un visiteur.

Fichier : app/tests/e2e/test_web_page.py
Rôle : vérifie toute la chaîne (navigateur, service, base de données) et
       cherche les défauts d'accessibilité de la page.
Utilise : Playwright, qui pilote Chrome (« page ») ; axe-core ; SERVICE_URL.
Utilisé par : le job « integration » du pipeline.
Limite : axe-core ne trouve qu'une partie des défauts d'accessibilité. Un
         audit humain reste nécessaire.
"""

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

UNKNOWN_TEXT = "/?source=en&target=de&text=never+saved"


def save_translation(page, text, translation):
    """Remplit le formulaire en bas de la page, puis l'envoie."""
    form = page.get_by_role("region", name="Enregistrer une traduction")
    form.get_by_label("Texte d'origine").fill(text)
    form.get_by_label("Traduction", exact=True).fill(translation)
    form.get_by_role("button", name="Enregistrer").click()


def result_of(page):
    return page.get_by_role("region", name="Résultat")


def test_visitor_saves_then_finds_a_translation(page, service_url):
    page.goto(service_url)
    save_translation(page, "good morning", "bonjour")
    expect(result_of(page)).to_contain_text("bonjour")

    page.goto(service_url)
    form = page.get_by_role("region", name="Chercher une traduction")
    form.get_by_label("Texte d'origine").fill("good morning")
    form.get_by_role("button", name="Chercher").click()
    expect(result_of(page)).to_contain_text("bonjour")


def test_visitor_is_told_when_nothing_is_found(page, service_url):
    page.goto(service_url + UNKNOWN_TEXT)
    expect(result_of(page)).to_contain_text("Aucune traduction connue")


# Sécurité : un texte qui contient du HTML est affiché, jamais exécuté.
def test_html_in_a_text_is_only_displayed(page, service_url):
    text = "<img src=x onerror=alert(1)>"
    page.goto(service_url)
    save_translation(page, "html", text)
    expect(result_of(page)).to_contain_text(text)
    expect(page.locator("img")).to_have_count(0)


# Accessibilité : certaines personnes n'utilisent pas de souris. Sur la page
# d'accueil, « Tab » va de champ en champ : deux langues, puis le texte.
def test_search_works_with_the_keyboard_only(page, service_url):
    page.goto(service_url)
    for _ in range(3):
        page.keyboard.press("Tab")
    page.keyboard.type("never saved")
    page.keyboard.press("Enter")
    expect(result_of(page)).to_be_visible()


@pytest.mark.parametrize("path", ["/", UNKNOWN_TEXT], ids=["home", "result"])
def test_page_has_no_accessibility_error(
    page, service_url, path, record_property
):
    page.goto(service_url + path)
    results = Axe().run(page)
    rules_passed = len(results.response["passes"])
    record_property(
        "axe",
        f"axe-core: {results.violations_count} errors,"
        f" {rules_passed} rules passed",
    )
    assert results.violations_count == 0, results.generate_report()
