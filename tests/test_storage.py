from app.storage.s3 import storage


async def test_temporary_url_is_signed_and_expires():
    urls = await storage.temporary_urls(["posts/a.jpg"])

    assert urls["posts/a.jpg"].startswith("http://localhost:9000/media/posts/a.jpg?")
    assert "X-Amz-Expires=3600" in urls["posts/a.jpg"]
