class ScoringService:
    def score(self, title: str | None, normalized_text: str) -> float:
        title_bonus = min(len(title or "") / 50, 1.0)
        body_bonus = min(len(normalized_text) / 4000, 1.0)
        return round((title_bonus * 0.3 + body_bonus * 0.7) * 100, 2)
