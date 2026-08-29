import json
from datetime import datetime
from pathlib import Path


class ReviewHistory:

    def __init__(self, file_path="review_history.json"):
        self.file_path = Path(file_path)

        if not self.file_path.exists():
            self.file_path.write_text("[]")

    def save(
        self,
        repository: str,
        review_type: str,
        result: dict,
    ):
        history = self.load()

        review = {
            "id": len(history) + 1,
            "repository": repository,
            "review_type": review_type,
            "timestamp": datetime.now().isoformat(),
            "result": result,
        }

        history.append(review)

        self.file_path.write_text(
            json.dumps(history, indent=2)
        )

        return review

    def load(self):
        try:
            return json.loads(
                self.file_path.read_text()
            )
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def get(self, review_id: int):
        history = self.load()

        for review in history:
            if review["id"] == review_id:
                return review

        return None