import re
from html import unescape
from html.parser import HTMLParser
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

try:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover - optional dependency
    PlaywrightTimeoutError = None
    sync_playwright = None


class CompanyResearchError(ValueError):
    pass


class CompanyPageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.meta_description = ""
        self.links = []
        self._capture_title = False
        self._text_parts = []
        self._ignored_tags = {"script", "style", "noscript", "svg"}
        self._ignored_depth = 0

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)

        if tag == "title":
            self._capture_title = True

        if tag in self._ignored_tags:
            self._ignored_depth += 1

        if tag == "meta":
            name = (attr_map.get("name") or attr_map.get("property") or "").lower()
            if name in {"description", "og:description"} and not self.meta_description:
                self.meta_description = clean_text(attr_map.get("content", ""))

        if tag == "a":
            href = attr_map.get("href")
            if href:
                self.links.append(href.strip())

    def handle_endtag(self, tag):
        if tag == "title":
            self._capture_title = False

        if tag in self._ignored_tags and self._ignored_depth > 0:
            self._ignored_depth -= 1

    def handle_data(self, data):
        if self._capture_title:
            self.title += data

        if self._ignored_depth == 0:
            text = clean_text(data)
            if text:
                self._text_parts.append(text)

    @property
    def visible_text(self):
        return " ".join(self._text_parts)


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", unescape(value or "")).strip()


def ensure_url(url: str) -> str:
    candidate = url.strip()
    if not candidate:
        raise ValueError("Company URL is required.")

    if not urlparse(candidate).scheme:
        candidate = f"https://{candidate}"

    parsed = urlparse(candidate)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Enter a valid company website URL.")

    return candidate


def extract_company_name(
    final_url: str, title: str, meta_description: str
) -> Optional[str]:
    for candidate in (title, meta_description):
        if not candidate:
            continue

        for separator in ("|", "-", ":", "\u2014", "\u2022"):
            if separator in candidate:
                head = clean_text(candidate.split(separator)[0])
                if 2 <= len(head) <= 80:
                    return head

        trimmed = clean_text(candidate)
        if 2 <= len(trimmed) <= 80:
            return trimmed

    hostname = urlparse(final_url).netloc.lower()
    if hostname.startswith("www."):
        hostname = hostname[4:]

    ignored_parts = {"com", "in", "org", "net", "co", "io", "ai"}
    parts = [part for part in hostname.split(".") if part and part not in ignored_parts]
    if parts:
        return " ".join(part.capitalize() for part in parts[:2])
    return None


def summarize_about(text: str, company_name: Optional[str]) -> Optional[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    keywords = (
        "about",
        "company",
        "mission",
        "team",
        "who we are",
        "build",
        "platform",
        "service",
    )

    selected = []
    lowered_name = company_name.lower() if company_name else ""
    for sentence in sentences:
        clean_sentence = clean_text(sentence)
        if len(clean_sentence) < 40:
            continue

        lower_sentence = clean_sentence.lower()
        if any(keyword in lower_sentence for keyword in keywords) or (
            lowered_name and lowered_name in lower_sentence
        ):
            selected.append(clean_sentence)

        if len(" ".join(selected)) >= 280:
            break

    if not selected:
        fallback = clean_text(text)[:280].rstrip()
        return fallback or None

    return " ".join(selected)[:320].rstrip()


def dedupe_keep_order(values):
    seen = set()
    unique = []
    for value in values:
        normalized = value.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        unique.append(value)
    return unique


def fetch_html_with_request(target_url: str):
    request = Request(
        target_url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/126.0.0.0 Safari/537.36"
            ),
            "Accept": (
                "text/html,application/xhtml+xml,application/xml;"
                "q=0.9,image/avif,image/webp,*/*;q=0.8"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        },
    )

    with urlopen(request, timeout=12) as response:
        content_type = response.headers.get("Content-Type", "")
        if "text/html" not in content_type.lower():
            raise ValueError("The URL did not return an HTML company page.")

        html = response.read(750_000).decode("utf-8", errors="ignore")
        final_url = response.geturl()

    return html, final_url


def extract_company_details(target_url: str, final_url: str, html: str):
    parser = CompanyPageParser()
    parser.feed(html)

    title = clean_text(parser.title)
    meta_description = clean_text(parser.meta_description)
    visible_text = parser.visible_text

    absolute_links = [
        urljoin(final_url, href)
        for href in parser.links
        if href and not href.startswith(("mailto:", "tel:", "#", "javascript:"))
    ]

    lowered_link_map = {link.lower(): link for link in absolute_links}
    careers_url = next(
        (
            link
            for lower, link in lowered_link_map.items()
            if any(
                keyword in lower
                for keyword in ("/careers", "/jobs", "/join-us", "/work-with-us")
            )
        ),
        None,
    )
    linkedin_url = next(
        (
            link
            for lower, link in lowered_link_map.items()
            if "linkedin.com/company/" in lower
        ),
        None,
    )
    social_links = dedupe_keep_order(
        [
            link
            for link in absolute_links
            if any(
                domain in link.lower()
                for domain in (
                    "linkedin.com",
                    "twitter.com",
                    "x.com",
                    "facebook.com",
                    "instagram.com",
                )
            )
        ]
    )[:6]

    emails = dedupe_keep_order(
        re.findall(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", html, re.IGNORECASE)
    )[:6]
    phones = dedupe_keep_order(
        [
            match.strip()
            for match in re.findall(r"(?:\+?\d[\d\s().-]{7,}\d)", html)
            if len(re.sub(r"\D", "", match)) >= 8
        ]
    )[:6]

    company_name = extract_company_name(final_url, title, meta_description)

    return {
        "requested_url": target_url,
        "final_url": final_url,
        "company_name": company_name,
        "page_title": title or None,
        "meta_description": meta_description or None,
        "about_summary": summarize_about(visible_text, company_name),
        "careers_url": careers_url,
        "linkedin_url": linkedin_url,
        "contact_emails": emails,
        "contact_phones": phones,
        "social_links": social_links,
    }


def should_try_browser_render(details) -> bool:
    text_signals = [
        details.get("page_title"),
        details.get("meta_description"),
        details.get("about_summary"),
        details.get("company_name"),
    ]
    if not any(text_signals):
        return True

    sparse_contact_data = (
        not details.get("careers_url")
        and not details.get("linkedin_url")
        and not details.get("contact_emails")
        and not details.get("contact_phones")
        and not details.get("social_links")
    )
    weak_summary = len((details.get("about_summary") or "").strip()) < 80
    return sparse_contact_data and weak_summary


def fetch_html_with_browser(target_url: str):
    if sync_playwright is None:
        return None, "Browser fallback is not available because Playwright is not installed."

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/126.0.0.0 Safari/537.36"
                ),
                locale="en-US",
            )
            page.goto(target_url, wait_until="domcontentloaded", timeout=20000)

            try:
                page.wait_for_load_state("networkidle", timeout=6000)
            except PlaywrightTimeoutError:
                pass

            page.wait_for_timeout(1200)
            html = page.content()
            final_url = page.url
            browser.close()
            return (html, final_url), None
    except Exception as exc:
        return None, f"Browser fallback could not open the site: {exc}"


def research_company(url: str):
    target_url = ensure_url(url)
    request_error = None

    try:
        html, final_url = fetch_html_with_request(target_url)
    except HTTPError as exc:
        request_error = exc
        browser_result, browser_error = fetch_html_with_browser(target_url)
        if browser_result:
            html, final_url = browser_result
        else:
            if exc.code == 403:
                raise CompanyResearchError(
                    "The company website blocked the direct request with HTTP 403. "
                    f"{browser_error or 'Browser fallback also failed.'}"
                ) from exc
            raise CompanyResearchError(
                f"Company site returned HTTP {exc.code}. "
                f"{browser_error or 'Browser fallback also failed.'}"
            ) from exc
    except URLError as exc:
        request_error = exc
        browser_result, browser_error = fetch_html_with_browser(target_url)
        if browser_result:
            html, final_url = browser_result
        else:
            raise CompanyResearchError(
                "Could not reach that company URL. "
                f"{browser_error or 'Browser fallback also failed.'}"
            ) from exc
    except ValueError as exc:
        raise CompanyResearchError(str(exc)) from exc

    details = extract_company_details(target_url, final_url, html)

    if should_try_browser_render(details):
        browser_result, browser_error = fetch_html_with_browser(target_url)
        if browser_result:
            browser_html, browser_final_url = browser_result
            browser_details = extract_company_details(
                target_url, browser_final_url, browser_html
            )
            if not should_try_browser_render(browser_details):
                details = browser_details
        elif request_error is not None and isinstance(request_error, HTTPError):
            raise CompanyResearchError(
                "The company website returned a limited page to the direct request, "
                "and browser fallback could not retrieve the fully rendered content. "
                f"{browser_error or ''}".strip()
            ) from request_error

    return details
