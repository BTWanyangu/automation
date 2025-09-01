import os

class Storage:
    def __init__(self, filename="liked_followers.txt"):
        self.filename = filename

    def save_liked(self, text):
        with open(self.filename, "a", encoding="utf-8") as f:
            f.write(text + "\n")

