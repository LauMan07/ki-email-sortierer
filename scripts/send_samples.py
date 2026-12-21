import json
import smtplib
from email.message import EmailMessage

SAMPLES_PFAD = "samples/emails.json"
HOST = "localhost"
PORT = 3025
EMPFAENGER = "demo@localhost"


def load_samples(pfad):
    with open(pfad, encoding="utf-8") as datei:
        samples = json.load(datei)
    return samples


def build_message(sample, an):
    msg = EmailMessage()
    msg["Subject"] = sample["betreff"]
    msg["From"] = sample["absender"]
    msg["To"] = an 
    msg.set_content(sample["text"])
    return msg


def send_all(samples, host, port, an):
    anzahl = 0
    with smtplib.SMTP(host, port) as server:
        for sample in samples:
            server.send_message(build_message(sample, an))
            anzahl = anzahl + 1
    print(f"{anzahl} Mails gesendet")


if __name__ == "__main__":
    samples = load_samples(SAMPLES_PFAD)
    send_all(samples, HOST, PORT, EMPFAENGER)