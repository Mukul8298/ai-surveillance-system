"""Create an optional review item in the same transaction as its event."""


def notify(db, event_id, label):
    message = (
        "Motion detected" if label == "motion" else f"{label.capitalize()} detected"
    )
    db.execute("INSERT INTO alerts(event_id,message) VALUES (?,?)", (event_id, message))
