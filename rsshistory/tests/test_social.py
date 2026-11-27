from datetime import timedelta
from django.contrib.auth.models import User

from utils.dateutils import DateUtils

from ..controllers import LinkDataController
from ..models import SocialData
from ..configuration import Configuration

from .fakeinternet import FakeInternetTestCase


class SocialDataTest(FakeInternetTestCase):
    def setUp(self):
        super().setUp()
        self.disable_web_pages()

        self.user = User.objects.create_user(
            username="TestUser", password="testpassword", is_staff=True
        )

    def test_create(self):

        entry = LinkDataController.objects.create(
            source_url="https://notsupported.com",
            link="https://notsupported.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        data = {"followers_count" : None,
                "rating" : None,
                "stars" : None,
                "thumbs_down" : 457784,
                "thumbs_up": 15783577,
                "upvote_ratio": 0.9718136922145872,
                "upvote_view_ratio": 0.006968351041263936,
                "view_count": 2265037583,
                "entry" : entry}
        item = SocialData.objects.create(**data)

        self.assertEqual(SocialData.objects.all().count(), 1)

    def test_get__unsupported(self):

        entry = LinkDataController.objects.create(
            source_url="https://notsupported.com",
            link="https://notsupported.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        social_data = SocialData.get(entry)

        self.assertFalse(social_data)

    def test_is_supported__github(self):
        entry = LinkDataController.objects.create(
            source_url="",
            link="https://github.com/rumca-js/Django-link-archive",
        )

        # call tested function
        status = SocialData.is_supported(entry)

        self.assertTrue(status)

    def test_is_supported__youtube(self):
        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        status = SocialData.is_supported(entry)

        self.assertTrue(status)

    def test_is_supported__reddit(self):
        entry = LinkDataController.objects.create(
            link="https://www.reddit.com/r/redditdev/comments/1hw8p3j/i_used_the_reddit_api_to_save_myself_time_with_my",
            title="The second link",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        status = SocialData.is_supported(entry)

        self.assertTrue(status)

    def test_get__github(self):
        entry = LinkDataController.objects.create(
            source_url="",
            link="https://github.com/rumca-js/Django-link-archive",
        )

        # call tested function
        social_data = SocialData.get(entry)

        self.assertFalse(social_data)

    def test_get__youtube(self):
        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        social_data = SocialData.get(entry)

        self.assertFalse(social_data)

    def test_get__reddit(self):
        entry = LinkDataController.objects.create(
            link="https://www.reddit.com/r/redditdev/comments/1hw8p3j/i_used_the_reddit_api_to_save_myself_time_with_my",
            title="The second link",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        social_data = SocialData.get(entry)

        self.assertFalse(social_data)

    def test_update__github(self):
        entry = LinkDataController.objects.create(
            source_url="",
            link="https://github.com/rumca-js/Django-link-archive",
        )

        # call tested function
        social_data = SocialData.update(entry)

        self.assertIsNotNone(social_data)
        self.assertEqual(social_data.stars, 5)

    def test_update__youtube(self):
        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # pre-existing record — should be replaced
        SocialData.objects.create(view_count=1, entry=entry)

        # call tested function
        social_data = SocialData.update(entry)

        self.assertIsNotNone(social_data)
        self.assertEqual(social_data.view_count, 15)
        self.assertEqual(social_data.thumbs_up, 1)
        self.assertEqual(social_data.thumbs_down, 0)

    def test_update__reddit(self):
        entry = LinkDataController.objects.create(
            link="https://www.reddit.com/r/redditdev/comments/1hw8p3j/i_used_the_reddit_api_to_save_myself_time_with_my",
            title="The second link",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        social_data = SocialData.update(entry)

        self.assertIsNotNone(social_data)
        self.assertEqual(social_data.upvote_ratio, 5)

    def test_update__hackernews(self):
        entry = LinkDataController.objects.create(
            link="https://news.ycombinator.com/item?id=12345",
            title="HN story",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        social_data = SocialData.update(entry)

        self.assertIsNotNone(social_data)
        self.assertEqual(social_data.upvote_diff, 5)

    def test_update__all_none(self):
        """When every metric returned by the server is None, no record is created."""
        from unittest.mock import patch, MagicMock
        import webtoolkit.socialdata as sd

        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=allnone",
            title="All-none test",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        empty_social = sd.SocialData()  # all fields default to None, len == 0

        with patch(
            "webtoolkit.RemoteUrl.get_social_properties", return_value=empty_social
        ):
            result = SocialData.update(entry)

        self.assertIsNone(result)
        self.assertFalse(SocialData.objects.filter(entry=entry).exists())

    def test_update__unsupported_domain(self):
        """Unsupported domains should not invoke the remote server via is_supported."""
        entry = LinkDataController.objects.create(
            source_url="https://notsupported.com",
            link="https://notsupported.com/article/123",
            title="Unsupported domain",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        result = SocialData.get(entry)

        self.assertIsNone(result)
        self.assertFalse(SocialData.objects.filter(entry=entry).exists())

    def test_update__remote_server_down(self):
        """When the crawling server is unreachable, get_from_server returns None."""
        from unittest.mock import patch

        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=serverdown",
            title="Server down test",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        with patch(
            "rsshistory.controllers.SystemOperationController.is_remote_server_down",
            return_value=True,
        ):
            result = SocialData.update(entry)

        self.assertIsNone(result)
        self.assertFalse(SocialData.objects.filter(entry=entry).exists())

    def test_update__replaces_existing(self):
        """Calling update() on an entry with an existing record deletes the old one."""
        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=replacetest",
            title="Replace test",
            bookmarked=False,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # Insert a stale record
        old_record = SocialData.objects.create(view_count=999, entry=entry)
        old_pk = old_record.pk

        # call tested function
        new_record = SocialData.update(entry)

        self.assertIsNotNone(new_record)
        self.assertEqual(new_record.view_count, 15)
        # Old record must be gone
        self.assertFalse(SocialData.objects.filter(pk=old_pk).exists())
        # Exactly one record for this entry
        self.assertEqual(SocialData.objects.filter(entry=entry).count(), 1)

    def test_cleanup(self):
        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        status = SocialData.cleanup()
        self.assertTrue(status)

    def test_truncate(self):
        entry = LinkDataController.objects.create(
            source_url="https://youtube.com",
            link="https://youtube.com/watch?v=bookmarked",
            title="The first link",
            bookmarked=True,
            date_published=DateUtils.from_string("2023-03-03;16:34", "%Y-%m-%d;%H:%M"),
            language="en",
        )

        # call tested function
        status = SocialData.truncate()
        self.assertEqual(SocialData.objects.all().count(), 0)
