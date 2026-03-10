import hashlib


class DeduperService:
    def hash_feed_entry(self, seed: str) -> str:
        return hashlib.sha256(seed.encode("utf-8")).hexdigest()

    def hash_text(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
