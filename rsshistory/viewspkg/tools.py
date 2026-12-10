"""
Some say "programming is a convesation". Maybe it is true.
In that case it looks as if one was totally drunk.
"""

from django.urls import reverse
from django.http import JsonResponse
from django.shortcuts import redirect

from collections import OrderedDict

from webtoolkit import (
    UrlLocation,
    RemoteUrl,
    BaseUrl,
    ContentLinkParser,
    is_status_code_invalid,
)

from ..apps import LinkDatabase
from ..models import (
    ConfigurationEntry,
    UserConfig,
    Gateway,
)
from ..controllers import (
    LinkDataController,
    BackgroundJobController,
    SystemOperationController,
)
from ..configuration import Configuration
from ..forms import (
    LinkInputForm,
    ScannerForm,
    ScannerContentsForm,
    LinkPropertiesForm,
)
from ..views import (
    ViewPage,
    SimpleViewPage,
    get_request_url_with_browser,
)
from ..pluginurl.urlhandler import UrlHandler


def get_errors(page_url):
    notes = []
    warnings = []
    errors = []

    link = page_url.url

    location = UrlLocation(link)
    config = Configuration.get_object().config_entry

    domain = location.get_domain().url
    is_allowed = page_url.is_allowed()

    # warnings
    if config.prefer_https_links and link.find("http://") >= 0:
        warnings.append(
            "Detected http protocol. Choose https if possible. It is a more secure protocol"
        )
    if config.prefer_non_www_links and domain.find("www.") >= 0:
        warnings.append(
            "Detected www in domain link name. Select non www link if possible"
        )
    if domain.lower() != domain:
        warnings.append("Link domain is not lowercase. Are you sure link name is OK?")
    if not is_allowed:
        warnings.append("Link is not allowed by site robots.txt")
    if link.find("?") >= 0:
        warnings.append("Link contains arguments. Is that intentional?")
    if link.find("#") >= 0:
        warnings.append("Link contains arguments. Is that intentional?")
    if location.get_port() and location.get_port() >= 0:
        warnings.append("Link contains port. Is that intentional?")
    if not location.is_web_link():
        warnings.append(
            "Not a web link. Expecting protocol://domain.tld styled location"
        )

    response = page_url.get_response()

    # errors
    if not location.is_protocolled_link():
        errors.append("Not a protocolled link. Forget http:// or https:// etc.?")
    if not response:
        errors.append("Information about page availability could not be obtained")
    if response:
        code = response.get_status_code()
        if is_status_code_invalid(code):
            errors.append("Invalid status code")

    if page_url.is_blocked():
        reason = page_url.get_block_reason()
        errors.append(
            "Web page is blocked. Check entry rules, configuration. Reason:{}".format(
                reason
            )
        )

    result = {}
    result["notes"] = notes
    result["warnings"] = warnings
    result["errors"] = errors

    return result


def json_page_properties(request):
    p = SimpleViewPage(request, ConfigurationEntry.ACCESS_TYPE_STAFF)
    if not p.is_allowed():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    if "link" not in request.GET:
        data = {}
        data["status"] = False
        data["errors"] = ["Link in not in arguments"]
        return JsonResponse(data, json_dumps_params={"indent": 4})

    system = SystemOperationController()
    if system.is_remote_server_down():
        data = {}
        data["status"] = False
        data["errors"] = ["Crawling server is down"]
        return JsonResponse(data, json_dumps_params={"indent": 4})

    url_ex = get_request_url_with_browser(request.GET)
    all_properties = url_ex.get_all_properties()

    if not all_properties:
        data = OrderedDict()
        data["properties"] = all_properties
        data["status"] = False
        data["errors"] = ["Could not obtain properties"]
        return JsonResponse(data, json_dumps_params={"indent": 4})

    for item in all_properties:
        if item["name"] == "Response":
            if "data" in item:
                if "hash" in item["data"]:
                    item["data"]["body_hash"] = str(item["data"]["body_hash"])
                    item["data"]["hash"] = str(item["data"]["hash"])

    data = OrderedDict()
    data["properties"] = all_properties
    data["status"] = True

    things = get_errors(url_ex)
    if things:
        data["errors"] = things["errors"]
        data["warnings"] = things["warnings"]
        data["notes"] = things["notes"]

    return JsonResponse(data, json_dumps_params={"indent": 4})


def page_show_props(request):
    p = ViewPage(request)
    p.set_title("Show page properties")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_STAFF)
    if data is not None:
        return data

    form = LinkPropertiesForm(request=request)
    p.context["form"] = form
    return p.render("page_show_properties.html")


def create_scanner_form(request, links):
    data = {}
    data["body"] = "\n".join(links)

    form = ScannerForm(initial=data, request=request)
    form.method = "POST"
    form.action_url = reverse("{}:page-add-many-links".format(LinkDatabase.name))
    return form


def get_scan_contents_links(link, contents):
    parser = ContentLinkParser(link, contents)

    c = Configuration.get_object().config_entry

    links = []
    if c.accept_non_domain_links:
        links.extend(parser.get_links())
    if c.accept_domain_links:
        links.extend(parser.get_domains())

    links = set(links)
    if link in links:
        links.remove(link)

    links = list(links)
    links = sorted(links)

    return links


def page_scan_link(request):
    def render_page_scan_input(link):
        h = UrlHandler(link)
        contents = h.get_text()

        links = get_scan_contents_links(link, contents)

        p.context["form"] = create_scanner_form(request, links)
        p.context["form_submit_button_name"] = "Add links"
        return p.render("form_basic.html")

    p = ViewPage(request)
    p.set_title("Scans page properties")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_STAFF)
    if data is not None:
        return data

    if request.method == "POST":
        form = LinkPropertiesForm(request.POST, request=request)
        if not form.is_valid():
            return p.render("form_basic.html")

        link = form.cleaned_data["link"]
        return render_page_scan_input(link)

    if request.method == "GET":
        if "link" not in request.GET:
            form = LinkPropertiesForm(request=request)
            form.method = "POST"

            p.context["form"] = form
            p.context["form_submit_button_name"] = "Scan"

            return p.render("form_basic.html")
        else:
            link = request.GET["link"]
            return render_page_scan_input(link)


def page_add_many_links(request):
    """
    Displays form, or textarea of available links.
    User can select which links will be added.
    """
    p = ViewPage(request)
    p.set_title("Scans page properties")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_STAFF)
    if data is not None:
        return data

    if request.method == "POST":
        form = ScannerForm(request.POST, request=request)
        if form.is_valid():
            links = form.cleaned_data["body"]
            tag = form.cleaned_data["tag"]

            links = links.split("\n")
            for link in links:
                link = link.strip()
                link = link.replace("\r", "")

                if link != "":
                    if UrlLocation(link).is_webpage_link():
                        BackgroundJobController.link_add(link, tag=tag, user=request.user)
                    else:
                        for extracted_link in ContentLinkParser(link, link).get_links():
                            BackgroundJobController.link_add(
                                extracted_link, tag=tag, user=request.user
                            )

        p.context["summary_text"] = "Added links"
        return p.render("go_back.html")

    else:
        p.context["summary_text"] = "Error"

        return p.render("go_back.html")


def page_scan_contents(request):
    """
    Displays form, or textarea of available links.
    User can select which links will be added.
    """
    p = ViewPage(request)
    p.set_title("Scans page properties")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_STAFF)
    if data is not None:
        return data

    if request.method == "POST":
        form = ScannerContentsForm(request.POST, request=request)
        if form.is_valid():
            contents = form.cleaned_data["body"]
            link = form.cleaned_data["url"]

            links = get_scan_contents_links(link, contents)

            form = create_scanner_form(request, links)
            p.context["form"] = form
            p.context["form_submit_button_name"] = "Add links"
            return p.render("form_basic.html")

        # form is invalid, it will display error
        return p.render("form_basic.html")

    else:
        form = ScannerContentsForm(request=request)

        form.method = "POST"
        form.action_url = reverse("{}:page-scan-contents".format(LinkDatabase.name))
        p.context["form_submit_button_name"] = "Scan"
        p.context["form"] = form

        return p.render("form_basic.html")


def _handle_download_url(request, title, action_name, download_fn):
    def queue_download(p, url):
        download_fn(url, user=request.user)
        p.context["summary_text"] = "Added to download queue"
        return p.render("go_back.html")

    p = ViewPage(request)
    p.set_title(title)

    uc = UserConfig.get(request.user)
    if not uc.can_download():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    p.context["form_submit_button_name"] = "Download"

    if request.method == "GET":
        if "page" not in request.GET:
            form = LinkInputForm(request=request)
            form.method = "POST"
            form.action_url = reverse("{}:{}".format(LinkDatabase.name, action_name))
            p.context["form"] = form
            return p.render("form_oneliner.html")

        return queue_download(p, request.GET["page"])

    form = LinkInputForm(request.POST, request=request)
    if not form.is_valid():
        p.context["summary_text"] = "Form is invalid"
        return p.render("summary_present.html")

    return queue_download(p, form.cleaned_data["link"])


def _handle_download_pk(request, pk, title, download_fn):
    p = ViewPage(request)
    p.set_title(title)

    uc = UserConfig.get(request.user)
    if not uc.can_download():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    p.context["form_submit_button_name"] = "Download"

    entry = LinkDataController.objects.filter(id=pk).first()
    if entry is not None:
        download_fn(entry, user=request.user)
        p.context["summary_text"] = "Added to download queue"
    else:
        p.context["summary_text"] = "Failed to add to download queue"

    return p.render("go_back.html")


def download_url(request):
    return _handle_download_url(
        request,
        "Download url",
        "download-url",
        BackgroundJobController.download_file,
    )


def download_music(request):
    return _handle_download_url(
        request,
        "Download music",
        "download-music-url",
        BackgroundJobController.download_music_url,
    )


def download_video(request):
    return _handle_download_url(
        request,
        "Download video",
        "download-video-url",
        BackgroundJobController.download_video_url,
    )


def download_music_pk(request, pk):
    return _handle_download_pk(
        request,
        pk,
        "Download music",
        BackgroundJobController.download_music,
    )


def download_video_pk(request, pk):
    return _handle_download_pk(
        request,
        pk,
        "Download video",
        BackgroundJobController.download_video,
    )


def is_url_allowed(request):
    def is_url_allowed_internal(p, link):
        config = Configuration.get_object().config_entry
        loc = config.remote_webtools_server_location
        url = RemoteUrl(url=link, remote_server_location=loc)

        response = url.get_response()
        status = response.is_allowed()

        if status:
            p.context["summary_text"] = (
                "{} is allowed by robots.txt".format(
                    link
                )
            )
        elif status is None:
            p.context["summary_text"] = (
                "{} Unknown status".format(
                    link
                )
            )
        else:
            p.context["summary_text"] = (
                "{} is NOT allowed by robots.txt".format(
                    link
                )
            )
        return p.render("summary_present.html")

    p = ViewPage(request)
    p.set_title("Is link allowed by robots.txt")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_ALL)
    if data is not None:
        return data

    if request.method == "GET":
        if "link" not in request.GET:
            form = LinkInputForm(request=request)
            form.method = "POST"
            form.action_url = reverse("{}:is-url-allowed".format(LinkDatabase.name))
            p.context["form"] = form

            return p.render("form_oneliner.html")

        else:
            url = request.GET["link"]

            return is_url_allowed_internal(p, url)

    else:
        form = LinkInputForm(request.POST, request=request)
        if not form.is_valid():
            p.context["summary_text"] = "Form is invalid"

            return p.render("summary_present.html")

        url = form.cleaned_data["link"]

        return is_url_allowed_internal(p, url)


def page_verify(request):
    def page_verify_internal(url):
        entries = LinkDataController.objects.filter(link=url)
        data = {}

        if entries.exists():
            entry = entries[0]
            data["entry"] = entry.get_map()
        else:
            c = Configuration.get_object().config_entry
            if c.auto_scan_new_entries:
                BackgroundJobController.link_add(url)

        domain_url = UrlLocation(url).get_domain().url
        if domain_url != url:
            domains = LinkDataController.objects.filter(link=domain_url)
            if domains.exists():
                domain = domains[0]
                data["domain"] = domain.get_map()

        return JsonResponse(data, json_dumps_params={"indent": 4})

    p = SimpleViewPage(request, ConfigurationEntry.ACCESS_TYPE_STAFF)
    if not p.is_allowed():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    p.context["form_submit_button_name"] = "Verify"

    if request.method == "GET":
        if "page" not in request.GET:
            form = LinkInputForm(request=request)
            form.method = "POST"
            form.action_url = reverse("{}:page-verify".format(LinkDatabase.name))
            p.context["form"] = form

            return p.render("form_oneliner.html")

        else:
            url = request.GET["page"]

            return page_verify_internal(url)

    else:
        form = LinkInputForm(request.POST, request=request)
        if not form.is_valid():
            p.context["summary_text"] = "Form is invalid"

            return p.render("summary_present.html")

        url = form.cleaned_data["link"]

        return page_verify_internal(url)


def search_engines(request):
    p = ViewPage(request)
    p.set_title("Search engines")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_ALL)
    if data is not None:
        return data

    Gateway.check_init()

    mapping = Gateway.get_types_mapping(
        [Gateway.TYPE_SEARCH_ENGINE, Gateway.TYPE_AI_BOT, Gateway.TYPE_DIGITAL_LIBRARY]
    )

    p.context["search_engines"] = mapping

    return p.render("search_engines.html")


def gateways(request):
    p = ViewPage(request)
    p.set_title("Gateways - useful places on the web")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_ALL)
    if data is not None:
        return data

    Gateway.check_init()

    mapping = Gateway.get_types_mapping(
        [
            Gateway.TYPE_GATEWAY,
            Gateway.TYPE_APP_STORE,
            Gateway.TYPE_POPULAR,
            Gateway.TYPE_FAVOURITE,
            Gateway.TYPE_SOCIAL_MEDIA,
            Gateway.TYPE_AUDIO_STREAMING,
            Gateway.TYPE_VIDEO_STREAMING,
            Gateway.TYPE_FILE_SHARING,
            Gateway.TYPE_MARKETPLACE,
            Gateway.TYPE_BANKING,
            Gateway.TYPE_OTHER,
        ]
    )

    p.context["gateways"] = mapping

    return p.render("gateways.html")


def gateways_initialize(request):
    p = ViewPage(request)
    p.set_title("Gateways initialization")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_ALL)
    if data is not None:
        return data
    Gateway.objects.all().delete()
    Gateway.populate()

    p.context["summary_text"] = "Initialized gateways"
    return p.render("go_back.html")


def cleanup_link(request):
    p = ViewPage(request)
    p.set_title("Cleanup Link")
    data = p.set_access(ConfigurationEntry.ACCESS_TYPE_LOGGED)
    if data is not None:
        return data

    if request.method == "POST":
        form = LinkInputForm(request.POST, request=request)
        if form.is_valid():
            link = form.cleaned_data["link"]

            link = UrlHandler.get_cleaned_link(link)

            summary_text = 'Cleaned up link: <a href="{}">{}</a>'.format(link, link)

            p.context["summary_text"] = summary_text

            return p.render("summary_present.html")
    else:
        form = LinkInputForm(request=request)
        form.method = "POST"

        p.context["form"] = form
        p.context["form_description_post"] = (
            "Internet is dangerous, so carefully select which links you add"
        )

        return p.render("form_oneliner.html")


def cleanup_link_json(request):
    p = SimpleViewPage(request, ConfigurationEntry.ACCESS_TYPE_LOGGED)
    if not p.is_allowed():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    data = {}
    links = set()

    if "link" in request.GET:
        original_link = request.GET["link"]
        cleaned_link = UrlHandler.get_cleaned_link(original_link)

        links.add(cleaned_link)

        links -= {original_link}

        data["links"] = sorted(links)
        data["status"] = True
    else:
        data["status"] = False

    return JsonResponse(data, json_dumps_params={"indent": 4})

def get_suggestions(original_link):
    """
    This function should be fast. It should not fetch real data from link
    """
    data = {}
    links = set()
    errors = []

    location = UrlLocation(url=original_link)
    links.add(location.get_no_arg_link().url)
    up_domain = location.up()
    if up_domain and up_domain.url:
        links.add(up_domain.url)

    config = Configuration.get_object().config_entry

    cleaned_link = UrlHandler.get_cleaned_link(url=original_link)
    links.add(cleaned_link)

    base_url = BaseUrl(url=original_link)
    canonical = base_url.get_canonical_url()
    if canonical:
        links.add(canonical)
        canonical_loc = UrlLocation(url=canonical)
        if canonical_loc.get_no_arg_link() and canonical_loc.get_no_arg_link().url:
            links.add(canonical_loc.get_no_arg_link().url)
    links.add(base_url.get_url())

    if config.accept_domain_links:
        links.add(location.get_domain().url)

    if original_link.endswith("/"):
        errors.append("Link should not end with slash")

    if not config.accept_domain_links and location.is_domain():
        errors.append(
            "This is domain link, and system is configured not to accept that"
        )

    if not config.accept_non_domain_links and not location.is_domain():
        errors.append(
            "This is not a domain link, and system is configured not to accept that"
        )

    if config.prefer_non_www_links and original_link.find("www") >= 0:
        errors.append("This link has www inside")

    if config.prefer_https_links and original_link.find("http://") >= 0:
        errors.append("This link has http inside, prefer https")

    if original_link.find("http://") >= 0:
        links.add(location.get_protocol_url("https"))

    if original_link.find("www.") >= 0:
        link = original_link.replace("www.", "")
        links.add(link)

    links.discard(None)
    links -= {original_link}

    data["links"] = sorted(links)
    data["errors"] = errors
    data["status"] = True

    return data


def link_input_suggestions_json(request):
    p = SimpleViewPage(request, ConfigurationEntry.ACCESS_TYPE_LOGGED)
    if not p.is_allowed():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    data = {"links": [], "errors": [], "status": False}
    if "link" in request.GET:
        data = get_suggestions(request.GET["link"])

    return JsonResponse(data, json_dumps_params={"indent": 4})


def source_input_suggestions_json(request):
    p = SimpleViewPage(request, ConfigurationEntry.ACCESS_TYPE_LOGGED)
    if not p.is_allowed():
        return redirect("{}:missing-rights".format(LinkDatabase.name))

    config = Configuration.get_object().config_entry

    data = {"links": [], "errors": [], "status": False}
    if "link" in request.GET:
        link = request.GET["link"]
        data = get_suggestions(link)

        loc = config.remote_webtools_server_location
        url = RemoteUrl(link, remote_server_location=loc)

        feeds = url.get_feeds()
        for feed in feeds:
            if feed not in data["links"] and feed != link:
                data["links"].append(feed)

    return JsonResponse(data, json_dumps_params={"indent": 4})
