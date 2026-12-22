from scripts.send_samples import build_message


def test_build_message():
    email = {
        "absender": "test@example.com",
        "betreff": "Testbetreff",
        "text": "Testinhalt",
    }
    message = build_message(email, "demo@localhost")
    assert message["From"] == "test@example.com"
    assert message["Subject"] == "Testbetreff"
    assert message["To"] == "demo@localhost"
    assert message.get_content() == "Testinhalt\n"
