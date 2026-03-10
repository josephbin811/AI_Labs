import html
import re
import unicodedata


class NormalizerService:
    whitespace_pattern = re.compile(r"\s+")

    def normalize(self, text: str) -> str:
        cleaned = html.unescape(text)
        cleaned = unicodedata.normalize("NFKC", cleaned)
        cleaned = cleaned.replace("\u00a0", " ")
        cleaned = self.whitespace_pattern.sub(" ", cleaned)
        return cleaned.strip()
