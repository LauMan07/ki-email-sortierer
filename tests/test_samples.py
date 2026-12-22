from scripts.send_samples import load_samples

KATEGORIEN = ["Anfrage", "Rechnung", "Spam", "Sonstiges"]


def test_anzahl():
    liste = load_samples("samples/emails.json")
    assert len(liste) == 30


def test_kategorie_erlaubt():
    liste = load_samples("samples/emails.json")
    for artikel in liste:
        assert artikel["erwartet"] in KATEGORIEN


def test_felder_nicht_leer():
    liste = load_samples("samples/emails.json")
    for artikel in liste:
        assert artikel["absender"] != ""
        assert artikel["betreff"] != ""
        assert artikel["text"] != ""
