from django.db import models
from django.db import DataError

from datetime import timedelta
from utils.dateutils import DateUtils
from webtoolkit import RemoteUrl, UrlLocation

from .entries import LinkDataModel
from .system import AppLogging


class SocialData(models.Model):
    entry = models.OneToOneField(
        LinkDataModel,
        on_delete=models.CASCADE,
    )

    thumbs_up = models.BigIntegerField(
        null=True,
        blank=True,
    )

    thumbs_down = models.BigIntegerField(
        null=True,
        blank=True,
    )

    view_count = models.BigIntegerField(
        null=True,
        blank=True,
    )

    rating = models.FloatField(
        null=True,
        blank=True,
        help_text="For various sites rating has different meaning.",
    )

    upvote_ratio = models.FloatField(
        null=True,
        blank=True,
        help_text="(Thumbs up - thumbs diff) / all thumbs.",
    )

    upvote_diff = models.FloatField(
        null=True,
        blank=True,
        help_text="Thumbs up - thumbs diff.",
    )

    upvote_view_ratio = models.FloatField(
        null=True,
        blank=True,
        help_text="(Thumbs up - thumbs diff) / view count.",
    )

    stars = models.BigIntegerField(
        null=True,
        blank=True,
    )

    followers_count = models.BigIntegerField(
        null=True,
        blank=True,
    )

    date_updated = models.DateTimeField(auto_now=True, help_text="Date of update")

    def is_supported(entry):
        from ..configuration import Configuration

        config = Configuration.get_object().config_entry
        if not config.enable_social_data:
            return False

        page = UrlLocation(entry.link)
        domain = page.get_domain().url
        if not domain:
            return False

        if domain.find("youtube.com") >= 0:
            return True
        if domain.find("github.com") >= 0:
            return True
        if domain.find("reddit.com") >= 0:
            return True
        if domain.find("news.ycombinator.com") >= 0:
            return True

        return False

    def get(entry):
        """
        Returns social data from memory, or adds social data job
        """
        from ..configuration import Configuration
        from ..controllers import BackgroundJobController

        social = SocialData.get_from_model(entry)
        if social:
            return social

        if not SocialData.is_supported(entry):
            return

        BackgroundJobController.link_download_social_data(entry)

    def update(entry):
        """
        Adds entry social data from web server
        """
        new_social = SocialData.get_from_server(entry)
        if new_social:
            social_data = SocialData.objects.filter(entry=entry)
            if social_data.exists():
                social_data.delete()

            try:
                return SocialData.objects.create(**new_social)
            except DataError as E:
                AppLogging.exc(E, info_text = "Data:{}".format(new_social))

    def get_from_model(entry):
        """
        Returns social data from model
        """
        from ..configuration import Configuration

        config = Configuration.get_object().config_entry

        social_datas = SocialData.objects.filter(entry=entry)
        if social_datas.exists():
            social_data = social_datas[0]

            return social_data

    _SOCIAL_MODEL_FIELDS = {
        "thumbs_up",
        "thumbs_down",
        "view_count",
        "rating",
        "upvote_ratio",
        "upvote_diff",
        "upvote_view_ratio",
        "stars",
        "followers_count",
    }

    def get_from_server(entry):
        """
        Returns social data from server via RemoteUrl.get_social_properties().
        Returns a dict of model-compatible fields with the entry attached,
        or None if the remote server is down / no metrics were returned.
        """
        from ..configuration import Configuration
        from ..controllers import SystemOperationController

        config = Configuration.get_object().config_entry

        if not config.remote_webtools_server_location:
            return None

        controller = SystemOperationController()
        if controller.is_remote_server_down():
            return None

        remote_url = RemoteUrl(
            url=entry.link,
            remote_server_location=config.remote_webtools_server_location,
            client_id=config.instance_title,
        )
        social_data = remote_url.get_social_properties()

        if len(social_data) == 0:
            return None

        if social_data.errors:
            for error in social_data.errors:
                AppLogging.warning(
                    "SocialData error for entry ID:{} link:{} — {}".format(
                        entry.id, entry.link, error
                    )
                )

        raw = social_data.to_dict()
        filtered = {
            key: value
            for key, value in raw.items()
            if key in SocialData._SOCIAL_MODEL_FIELDS
        }
        filtered["entry"] = entry
        return filtered

    def is_all_none(json_obj):
        """
        Returns indication if json object elements are all true
        """
        # indicator of unsupported on crawler buddy
        all_values_are_none = True
        for key, value in json_obj.items():
            if value is not None:
                all_values_are_none = False

        return all_values_are_none

    def cleanup(cfg=None):
        """
        Cleans up the table
        """
        from ..configuration import Configuration

        config = Configuration.get_object().config_entry

        BATCH_SIZE = 1000

        if config.enable_social_data:
            if config.days_to_remove_social_data == 0:
                return

            five_days_ago = DateUtils.get_datetime_now_utc() - timedelta(
                days=config.days_to_remove_social_data
            )

            while True:
                old_ids = list(
                    SocialData.objects.filter(
                        date_updated__lt=five_days_ago
                    ).values_list("id", flat=True)[:BATCH_SIZE]
                )
                if not old_ids:
                    break
                SocialData.objects.filter(id__in=old_ids).delete()

        if not config.enable_social_data:
            SocialData.truncate(cfg)

        return True

    def truncate(cfg=None):
        """
        Truncates the table
        """
        BATCH_SIZE = 1000

        social_datas = SocialData.objects.all()
        social_datas.delete()

        # while social_datas.exists():
        #    social_datas[:BATCH_SIZE].delete()
