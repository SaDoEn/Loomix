from app.services.feed_service import FeedService
from tests.fakes import FakeCircleRepository, FakeFeedRepository

ME, FRIEND, AUTHOR, NOT_FOLLOWED = 1, 2, 3, 4


async def test_circle_posts_only_from_followed_who_added_me():
    feed = FakeFeedRepository({(ME, FRIEND), (ME, AUTHOR)})
    circle = FakeCircleRepository({(FRIEND, ME), (NOT_FOLLOWED, ME), (ME, AUTHOR)})

    await FeedService(feed, circle).page(ME, before_id=None, limit=12)

    assert feed.asked == ({FRIEND, AUTHOR}, {FRIEND}, None, 12)
