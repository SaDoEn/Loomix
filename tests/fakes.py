from datetime import datetime
from types import SimpleNamespace
from app.models.visibility import Visibility


def make_media(media_id: int, owner_id: int, visibility: Visibility = Visibility.PUBLIC):
    return SimpleNamespace(id=media_id, owner_id=owner_id, visibility=visibility)


def make_user(user_id: int):
    return SimpleNamespace(id=user_id)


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

    async def save(self):
        pass

    async def list_posts(self, owner_id):
        return [item for item in self.items.values() if item.owner_id == owner_id]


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


class FakeCircleRepository:
    def __init__(self, pairs=()):
        self.pairs = set(pairs)

    async def find(self, owner_id, member_id):
        pair = (owner_id, member_id)
        return pair if pair in self.pairs else None

    async def add(self, owner_id, member_id):
        self.pairs.add((owner_id, member_id))

    async def remove(self, pair):
        self.pairs.discard(pair)

    async def member_ids(self, owner_id):
        return {member for owner, member in self.pairs if owner == owner_id}

    async def owner_ids(self, member_id):
        return {owner for owner, member in self.pairs if member == member_id}

class FakeUserRepository:
    def __init__(self, users=()):
        self.items = {item.id: item for item in users}

    async def get(self, user_id):
        return self.items.get(user_id)



class FakeFeedRepository:
    def __init__(self, follows=()):
        self.follows = set(follows)
        self.asked = None

    async def following_ids(self, user_id):
        return {target for follower, target in self.follows if follower == user_id}

    async def list_posts(self, owner_ids, circle_owner_ids, before_id, limit):
        self.asked = (owner_ids, circle_owner_ids, before_id, limit)
        return []
    
    async def avatar_keys(self, owner_ids):
        return {}
