class Nota:
    def __init__(self, title, note):
        self.title = title
        self.note = note

    def __str__(self):
        return f"Titulo: {self.title}"

    def to_dict(self):
        return {
            "titulo": self.title,
            "conteudo_cifrado": self.note
        }
