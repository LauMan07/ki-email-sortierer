import json

DATEIEN = [
    "workflows/email-sortierer.json",
    "workflows/fehler-benachrichtigung.json",
]


def load_workflow(pfad):
    with open(pfad, encoding="utf-8") as datei:
        return json.load(datei)


def test_keine_gepinnten_daten():
    for pfad in DATEIEN:
        workflow = load_workflow(pfad)
        assert workflow["pinData"] == {}


def test_chat_id_ist_platzhalter():
    for pfad in DATEIEN:
        workflow = load_workflow(pfad)
        for node in workflow["nodes"]:
            if "chatId" in node["parameters"]:
                assert node["parameters"]["chatId"] == "DEINE_CHAT_ID"
