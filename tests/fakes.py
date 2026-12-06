from datetime import datetime
from types import SimpleNamespace


def make_media(media_id: int, owner_id: int):
    return SimpleNamespace(id=media_id, owner_id=owner_id)


def make_comment(comment_id: int, user_id: int, media_id: int, text: str = "привіт"):
    return SimpleNamespace(
        id=comment_id,
        user_id=user_id,
        media_id=media_id,
        text=text,
        created_at=datetime(2026, 1, 1),
    )


class FakeMediaRepository:
    def __init__(self, media=()):
        self.items = {item.id: item for item in media}

    async def get(self, media_id):
        return self.items.get(media_id)


class FakeCommentRepository:
    def __init__(self, comments=(), usernames=None):
        self.items = {item.id: item for item in comments}
        self.usernames = usernames or {}

    async def list_with_authors(self, media_id):
        return [
            (comment, self.usernames.get(comment.user_id, "user"))
            for comment in self.items.values()
            if comment.media_id == media_id
        ]

    async def get(self, comment_id, media_id):
        comment = self.items.get(comment_id)
        return comment if comment and comment.media_id == media_id else None

    async def add(self, user_id, media_id, text):
        comment = make_comment(max(self.items, default=0) + 1, user_id, media_id, text)
        self.items[comment.id] = comment
        return comment

    async def remove(self, comment):
        del self.items[comment.id]


class FakeLikeRepository:
    def __init__(self):
        self.pairs = set()

    async def find(self, user_id, media_id):
        return (user_id, media_id) if (user_id, media_id) in self.pairs else None

    async def add(self, user_id, media_id):
        self.pairs.add((user_id, media_id))

    async def remove(self, like):
        self.pairs.discard(like)

    async def count(self, media_id):
        return sum(1 for _, liked_media in self.pairs if liked_media == media_id)