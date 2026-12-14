
import re


class TextCleanerService:

    @staticmethod
    def clean(text: str) -> str:
        if not text:
            return ""

        # Remove null characters.
        text = text.replace("\x00", "")

        # Normalize line endings.
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Normalize horizontal whitespace.
        text = re.sub(r"[ \t]+", " ", text)

        # Remove excessive blank lines.
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove leading and trailing whitespace.
        text = text.strip()

        return text
