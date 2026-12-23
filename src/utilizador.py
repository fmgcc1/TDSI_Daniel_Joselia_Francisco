class User:
    def __init__(self, name, hash, salt, notes=None):
        self.name = name
        self.hash = hash
        self.salt = salt
        self.notes = notes if notes is not None else []

    def addNote(self, note):
        self.notes.append(note)

    def __str__(self):
        return f"User: {self.name} | Notes: {len(self.notes)}"

    def to_dict(self):
        return {
            "hash": self.hash,
            "salt": self.salt,
            "notes": [note.to_dict() for note in self.notes]
        }