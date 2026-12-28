# 蛋蛋鸭 FongMi 爬虫 v1.0.0（Pax，2026-12-26）

import base64
import hashlib
import html
import json
import random
import re
import urllib.parse

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass

DEFAULT_HOST = "https://www.dandanya.pro"
USER_AGENT = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
STATIC_CHARS = "PXhw7UT1B0a9kQDKZsjIASmOezxYG4CHo5Jyfg2b8FLpEvRr3WtVnlqMidu6cN"
ASPECT_RATIO = 0.75
TIMEOUT_MS = 8000
BAR28 = "━" * 28
BRAND_ACTOR = "🦋 TG群: @tvshare23"
BRAND_DIRECTOR = "🦋 蝴蝶影视"

CATEGORIES = [
    {
        "type_id": "1",
        "type_name": "电影",
    },
    {
        "type_id": "2",
        "type_name": "剧集",
    },
    {
        "type_id": "3",
        "type_name": "综艺",
    },
    {
        "type_id": "4",
        "type_name": "动漫",
    },
    {
        "type_id": "new",
        "type_name": "今日更新",
    },
    {
        "type_id": "hot",
        "type_name": "热榜",
    },
]

TYPE_NAMES = {
    "1": "电影",
    "2": "剧集",
    "3": "综艺",
    "4": "动漫",
    "new": "今日更新",
    "hot": "热榜",
}

ORDER_OPTIONS = [
    [
        "time",
        "时间排序",
    ],
    [
        "hits",
        "人气排序",
    ],
    [
        "score",
        "评分排序",
    ],
]

FILTER_TABLE = {
    "1": {
        "genre": [
            "喜剧",
            "爱情",
            "恐怖",
            "动作",
            "科幻",
            "剧情",
            "战争",
            "警匪",
            "犯罪",
            "动画",
            "奇幻",
            "武侠",
            "冒险",
            "枪战",
            "悬疑",
            "惊悚",
            "经典",
            "青春",
            "文艺",
            "微电影",
            "古装",
            "历史",
            "运动",
            "农村",
            "儿童",
            "网络电影",
        ],
        "area": [
            "大陆",
            "香港",
            "台湾",
            "美国",
            "法国",
            "英国",
            "日本",
            "韩国",
            "德国",
            "泰国",
            "印度",
            "意大利",
            "西班牙",
            "加拿大",
            "其他",
        ],
        "lang": [
            "国语",
            "英语",
            "粤语",
            "闽南语",
            "韩语",
            "日语",
            "法语",
            "德语",
            "其它",
        ],
        "year": [
            "2026",
            "2025",
            "2024",
            "2023",
            "2022",
            "2021",
            "2020",
            "2019",
            "2018",
            "2017",
            "2016",
            "2015",
            "2014",
            "2013",
            "2012",
            "2011",
            "2010",
        ],
    },
    "2": {
        "genre": [
            "古装",
            "战争",
            "青春偶像",
            "喜剧",
            "家庭",
            "犯罪",
            "动作",
            "奇幻",
            "剧情",
            "历史",
            "经典",
            "乡村",
            "情景",
            "商战",
            "网剧",
            "其他",
        ],
        "area": [
            "内地",
            "韩国",
            "香港",
            "台湾",
            "日本",
            "美国",
            "泰国",
            "英国",
            "新加坡",
            "其他",
        ],
        "lang": [
            "国语",
            "英语",
            "粤语",
            "闽南语",
            "韩语",
            "日语",
            "其它",
        ],
        "year": [
            "2026",
            "2025",
            "2024",
            "2023",
            "2022",
            "2021",
            "2020",
            "2019",
            "2018",
            "2017",
            "2016",
            "2015",
            "2014",
            "2013",
            "2012",
            "2011",
            "2010",
            "2009",
            "2008",
            "2006",
            "2005",
            "2004",
        ],
    },
    "3": {
        "genre": [
            "选秀",
            "情感",
            "访谈",
            "播报",
            "旅游",
            "音乐",
            "美食",
            "纪实",
            "曲艺",
            "生活",
            "游戏互动",
            "财经",
            "求职",
        ],
        "area": [
            "内地",
            "港台",
            "日韩",
            "欧美",
        ],
        "lang": [
            "国语",
            "英语",
            "粤语",
            "闽南语",
            "韩语",
            "日语",
            "其它",
        ],
        "year": [
            "2026",
            "2025",
            "2024",
            "2023",
            "2022",
            "2021",
            "2020",
            "2019",
            "2018",
            "2017",
            "2016",
            "2015",
            "2014",
            "2013",
            "2012",
            "2011",
            "2010",
            "2009",
            "2008",
            "2007",
            "2006",
            "2005",
            "2004",
        ],
    },
    "4": {
        "genre": [
            "情感",
            "科幻",
            "热血",
            "推理",
            "搞笑",
            "冒险",
            "萝莉",
            "校园",
            "动作",
            "机战",
            "运动",
            "战争",
            "少年",
            "少女",
            "社会",
            "原创",
            "亲子",
            "益智",
            "励志",
            "其他",
        ],
        "area": [
            "国产",
            "日本",
            "欧美",
            "其他",
        ],
        "lang": [
            "国语",
            "英语",
            "粤语",
            "闽南语",
            "韩语",
            "日语",
            "其它",
        ],
        "year": [
            "2026",
            "2025",
            "2024",
            "2023",
            "2022",
            "2021",
            "2020",
            "2019",
            "2018",
            "2017",
            "2016",
            "2015",
            "2014",
            "2013",
            "2012",
            "2011",
            "2010",
            "2009",
            "2008",
            "2007",
            "2006",
            "2005",
            "2004",
        ],
    },
}

POSTER_CARD_RE = re.compile(
    r'<a\s+href="/detail/(\d+)\.html"\s+title="([^"]+)"\s+class="module-poster-item module-item">([\s\S]*?)</a>'
)
CARD_ITEM_RE = re.compile(
    r'<div class="module-card-item module-item[^"]*">([\s\S]*?)<div class="module-card-item-footer">'
)
CARD_ID_RE = re.compile(r'href="/detail/(\d+)\.html" class="module-card-item-poster"')
CARD_TITLE_RE = re.compile(
    r'module-card-item-title">\s*<a href="/detail/\d+\.html"><strong>([^<]+)</strong>'
)
NOTE_RE = re.compile(r'module-item-note">([^<]*)<')
POSTER_RE = re.compile(r'data-original="([^"]+)"')
CARD_CLASS_RE = re.compile(r'module-card-item-class">([^<]*)<')
PAGE_LINK_RE = re.compile(
    r'<a href="([^"]+)"[^>]*class="page-link[^"]*"[^>]*>([\s\S]*?)</a>'
)
DETAIL_TITLE_RE = re.compile(r'module-info-heading">\s*<h1>([^<]+)</h1>')
DETAIL_POSTER_RE = re.compile(
    r'module-info-poster">[\s\S]*?data-original="([^"]+)"'
)
TAG_BLOCK_RE = re.compile(
    r'module-info-tag">([\s\S]*?)</div>\s*<div class="module-mobile-play">'
)
TAG_LINK_RE = re.compile(
    r'<a title="([^"]*)" href="/show/(\d+)-([^"]*)">([^<]+)</a>'
)
GENRE_LINK_RE = re.compile(r'<a href="/show/(\d+)---([^"]+)">([^<]+)</a>')
SYNOPSIS_RE = re.compile(
    r'module-info-introduction-content">\s*<p>([\s\S]*?)</p>'
)
SOURCE_NAME_RE = re.compile(
    r'module-tab-item tab-item" data-dropdown-value="([^"]+)"'
)
EPISODE_RE = re.compile(
    r'class="module-play-list-link" href="/play/(\d+)-(\d+)-(\d+)\.html"[^>]*><span>([^<]+)</span>'
)
PLAYER_DATA_RE = re.compile(r'var player_aaaa=(\{[\s\S]*?\})</script>')


def _text(raw):
    if raw is None:
        return ""
    text = re.sub(r"<[^>]*>", " ", str(raw))
    text = html.unescape(text)
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _clean_ep_name(raw):
    text = _text(raw)
    text = text.replace("$", "＄")
    text = text.replace("#", "＃")
    return text


def _format_remarks(meta):
    clean_meta = _text(meta)
    if clean_meta:
        return "%s | %s" % ("蝴蝶影视", clean_meta)
    return "蝴蝶影视"


def _img_mime(raw):
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw.startswith(b"GIF87a") or raw.startswith(b"GIF89a"):
        return "image/gif"
    if len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    if len(raw) >= 12 and raw[4:8] == b"ftyp" and raw[8:12] in (b"avif", b"avis"):
        return "image/avif"
    return ""


def _options(values):
    result = []
    result.append(
        {
            "n": "全部",
            "v": "",
        }
    )
    seen = set()
    for value in values:
        text = str(value).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        result.append(
            {
                "n": text,
                "v": text,
            }
        )
    return result


def _filter_rows(type_id):
    table = FILTER_TABLE.get(type_id)
    if not table:
        return []
    order_options = []
    order_options.append(
        {
            "n": "全部",
            "v": "",
        }
    )
    for pair in ORDER_OPTIONS:
        order_options.append(
            {
                "n": pair[1],
                "v": pair[0],
            }
        )
    return [
        {
            "key": "genre",
            "name": "类型",
            "init": "",
            "value": _options(table.get("genre", [])),
        },
        {
            "key": "area",
            "name": "地区",
            "init": "",
            "value": _options(table.get("area", [])),
        },
        {
            "key": "lang",
            "name": "语言",
            "init": "",
            "value": _options(table.get("lang", [])),
        },
        {
            "key": "year",
            "name": "年份",
            "init": "",
            "value": _options(table.get("year", [])),
        },
        {
            "key": "order",
            "name": "排序",
            "init": "",
            "value": order_options,
        },
    ]


def _b64_decode_text(value):
    text = str(value).strip()
    text = text.replace("-", "+").replace("_", "/")
    text += "=" * (-len(text) % 4)
    return base64.b64decode(text).decode("utf-8", "ignore")


class Spider(BaseSpider):
    def __init__(self):
        try:
            super(Spider, self).__init__()
        except Exception:
            pass
        self.host = DEFAULT_HOST
        self._cookies = {}

    def init(self, extend=""):
        text = str(extend or "").strip()
        host = ""
        if text.startswith("{"):
            try:
                data = json.loads(text)
            except Exception:
                data = {}
            if isinstance(data, dict):
                host = str(data.get("host") or "").strip()
        elif text.startswith("http://") or text.startswith("https://"):
            host = text
        if host.startswith("http://") or host.startswith("https://"):
            self.host = host.rstrip("/")
        return None

    def isVideoFormat(self, url):
        text = str(url or "").lower()
        path = urllib.parse.urlsplit(text).path
        if path.endswith(".m3u8"):
            return True
        if path.endswith(".mp4"):
            return True
        if path.endswith(".flv"):
            return True
        if path.endswith(".ts"):
            return True
        if "format=.m3u8" in text:
            return True
        if "format=.mp4" in text:
            return True
        return False

    def manualVideoCheck(self):
        return True

    def _abs(self, value):
        url = _text(value)
        if not url:
            return ""
        if url.startswith("http://") or url.startswith("https://"):
            return url
        if url.startswith("//"):
            return "https:" + url
        if url.startswith("/"):
            return self.host + url
        return self.host + "/" + url

    def _pic(self, value):
        url = self._abs(value)
        if not url:
            return ""
        return self.proxyUrl(
            {
                "type": "img",
                "url": url,
            }
        )

    def _get_cookie(self):
        cookie = self._cookies.get(self.host, "")
        if cookie:
            return cookie
        getter = getattr(self.net, "getCookie", None)
        if getter is not None:
            stored = str(getter(self.host + "/") or "")
            match = re.search(r"PHPSESSID=([^;,\s]+)", stored)
            if match:
                cookie = "PHPSESSID=" + match.group(1)
                self._cookies[self.host] = cookie
        return cookie

    def _set_cookie(self, cookie):
        if not cookie:
            return
        self._cookies[self.host] = cookie
        setter = getattr(self.net, "setCookie", None)
        if setter is not None:
            setter(self.host + "/", cookie + "; path=/")

    def _clear_cookie(self):
        self._cookies.pop(self.host, None)
        setter = getattr(self.net, "setCookie", None)
        if setter is not None:
            setter(
                self.host + "/",
                "PHPSESSID=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT",
            )

    def _headers(self, referer, post=False):
        headers = {
            "User-Agent": USER_AGENT,
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
            "Connection": "keep-alive",
        }
        if referer:
            headers["Referer"] = referer
        cookie = self._get_cookie()
        if cookie:
            headers["Cookie"] = cookie
        if post:
            headers["X-Requested-With"] = "XMLHttpRequest"
        return headers

    def _update_cookie(self, headers):
        if not isinstance(headers, dict):
            return
        raw = ""
        for key in headers:
            if str(key).lower() == "set-cookie":
                value = headers[key]
                if isinstance(value, list):
                    raw = "; ".join([str(item) for item in value])
                else:
                    raw = str(value)
                break
        match = re.search(r"PHPSESSID=([^;,\s]+)", raw)
        if match:
            self._set_cookie("PHPSESSID=" + match.group(1))

    def _raw_request(self, method, url, referer="", data=None):
        options = {
            "headers": self._headers(referer, method == "POST"),
            "timeout": TIMEOUT_MS,
            "cookie": True,
        }
        if method == "POST":
            options["method"] = "POST"
            options["postType"] = "form"
            options["data"] = data or {}
        response = self.net.req(url, options)
        if not isinstance(response, dict):
            raise ValueError("请求失败")
        if response.get("error"):
            raise ValueError(str(response.get("error"))[:120])
        self._update_cookie(response.get("headers") or {})
        content = response.get("content", "")
        if isinstance(content, bytes):
            content = content.decode("utf-8", "ignore")
        elif content is None:
            content = ""
        else:
            content = str(content)
        return {
            "code": int(response.get("code", 0) or 0),
            "content": content,
            "headers": response.get("headers") or {},
        }

    def _is_verify_page(self, markup):
        if not markup or "robot.php" not in markup:
            return False
        if "人机验证" in markup:
            return True
        if "防火墙正在检查" in markup:
            return True
        return False

    def _encrypt(self, value, static_chars):
        chars = static_chars or STATIC_CHARS
        encoded = ""
        for char in str(value):
            index = chars.find(char)
            if index >= 0:
                code = chars[(index + 3) % len(chars)]
            else:
                code = char
            encoded += random.choice(chars)
            encoded += code
            encoded += random.choice(chars)
        return base64.b64encode(encoded.encode("utf-8")).decode("ascii")

    def _fetch_page(self, url, referer=""):
        ref = referer or (self.host + "/")
        response = self._raw_request("GET", url, ref)
        markup = response["content"]
        if self._is_verify_page(markup):
            static_match = re.search(r'staticchars\s*=\s*"([^"]+)"', markup)
            static_chars = STATIC_CHARS
            if static_match:
                static_chars = static_match.group(1)
            token_match = re.search(r'token\s*=\s*encrypt\("([^"]+)"\)', markup)
            if not token_match:
                raise ValueError("验证页 token 解析失败")
            robot_path = "/robot.php"
            robot_match = re.search(r"url\s*=\s*'([^']+)'", markup)
            if robot_match:
                robot_path = robot_match.group(1)
            robot_url = self._abs(robot_path)
            data = {
                "value": self._encrypt(url, static_chars),
                "token": self._encrypt(token_match.group(1), static_chars),
            }
            self._raw_request("POST", robot_url, url, data)
            response = self._raw_request("GET", url, ref)
            markup = response["content"]
            if self._is_verify_page(markup):
                raise ValueError("人机验证未通过")
        return response["code"], markup

    def _fetch_ok(self, url, referer="", label="请求"):
        code, markup = self._fetch_page(url, referer)
        if code < 200 or code >= 300:
            raise ValueError("%s失败: %d" % (label, code))
        return markup

    def _to_page(self, pg):
        try:
            page = int(pg)
        except Exception:
            return 1
        if page < 1:
            return 1
        return page

    def _page_result(self, items, page, pagecount, limit):
        if pagecount < 1:
            pagecount = 1
        return {
            "list": items,
            "page": int(page),
            "pagecount": int(pagecount),
            "limit": int(limit),
            "total": len(items),
        }

    def _parse_pagecount(self, markup, page):
        pagecount = page
        for match in PAGE_LINK_RE.finditer(markup):
            href = html.unescape(match.group(1))
            found = re.search(r"-(\d+)---\.html(?:\?|$)", href)
            if found:
                value = int(found.group(1))
                if value > pagecount:
                    pagecount = value
        return pagecount

    def _card(self, item):
        meta = item.get("note") or item.get("genre") or ""
        return {
            "vod_id": item["vid"],
            "vod_name": item["title"],
            "vod_pic": self._pic(item.get("poster", "")),
            "vod_remarks": _format_remarks(meta),
            "style": {
                "type": "rect",
                "ratio": ASPECT_RATIO,
            },
        }

    def _parse_poster_cards(self, markup):
        items = []
        seen = set()
        for match in POSTER_CARD_RE.finditer(markup):
            vid = match.group(1)
            if vid in seen:
                continue
            title = _text(match.group(2))
            if not title:
                continue
            block = match.group(3)
            note_match = NOTE_RE.search(block)
            poster_match = POSTER_RE.search(block)
            item = {
                "vid": vid,
                "title": title,
                "poster": poster_match.group(1) if poster_match else "",
                "note": _text(note_match.group(1)) if note_match else "",
                "genre": "",
            }
            seen.add(vid)
            items.append(item)
        return items

    def _parse_card_items(self, markup):
        items = []
        seen = set()
        for match in CARD_ITEM_RE.finditer(markup):
            block = match.group(1)
            id_match = CARD_ID_RE.search(block)
            if not id_match:
                continue
            vid = id_match.group(1)
            if vid in seen:
                continue
            title_match = CARD_TITLE_RE.search(block)
            title = _text(title_match.group(1)) if title_match else ""
            if not title:
                continue
            note_match = NOTE_RE.search(block)
            poster_match = POSTER_RE.search(block)
            class_match = CARD_CLASS_RE.search(block)
            item = {
                "vid": vid,
                "title": title,
                "poster": poster_match.group(1) if poster_match else "",
                "note": _text(note_match.group(1)) if note_match else "",
                "genre": _text(class_match.group(1)) if class_match else "",
            }
            seen.add(vid)
            items.append(item)
        return items

    def _cards(self, items):
        return [self._card(item) for item in items]

    def homeContent(self, filter):
        classes = []
        for item in CATEGORIES:
            classes.append(
                {
                    "type_id": item["type_id"],
                    "type_name": item["type_name"],
                }
            )
        result = {
            "class": classes,
        }
        if filter:
            filters = {}
            for type_id in ("1", "2", "3", "4"):
                filters[type_id] = _filter_rows(type_id)
            result["filters"] = filters
        return result

    def homeVideoContent(self):
        markup = self._fetch_ok(self.host + "/", self.host + "/", "首页请求")
        items = self._parse_poster_cards(markup)[:30]
        if not items:
            raise ValueError("首页无内容")
        return self._page_result(self._cards(items), 1, 1, 30)

    def _show_url(self, type_id, extend, page):
        area = str(extend.get("area") or "").strip()
        order = str(extend.get("order") or "").strip()
        genre = str(extend.get("genre") or "").strip()
        lang = str(extend.get("lang") or "").strip()
        year = str(extend.get("year") or "").strip()
        segments = [
            str(type_id),
            urllib.parse.quote(area, safe=""),
            urllib.parse.quote(order, safe=""),
            urllib.parse.quote(genre, safe=""),
            urllib.parse.quote(lang, safe=""),
            "",
            "",
            "",
            str(page) if page > 1 else "",
            "",
            "",
            urllib.parse.quote(year, safe=""),
        ]
        return "%s/show/%s.html" % (self.host, "-".join(segments))

    def categoryContent(self, tid, pg, filter, extend):
        if not isinstance(extend, dict):
            extend = {}
        page = self._to_page(pg)
        type_id = str(tid or "").strip()
        if type_id in ("new", "hot"):
            if page > 1:
                return self._page_result([], page, 1, 100)
            url = "%s/label/%s.html" % (self.host, type_id)
            markup = self._fetch_ok(url, self.host + "/", "分类请求")
            if type_id == "hot":
                items = self._parse_card_items(markup)
            else:
                items = self._parse_poster_cards(markup)
            if not items:
                raise ValueError("分类无内容")
            return self._page_result(self._cards(items), page, 1, 100)
        if type_id.isdigit():
            url = self._show_url(type_id, extend, page)
            markup = self._fetch_ok(url, self.host + "/", "分类请求")
            items = self._parse_poster_cards(markup)
            pagecount = self._parse_pagecount(markup, page)
            if not items and page <= pagecount:
                raise ValueError("分类无内容")
            return self._page_result(self._cards(items), page, pagecount, 40)
        url = "%s/label/%s.html" % (
            self.host,
            urllib.parse.quote(type_id, safe=""),
        )
        markup = self._fetch_ok(url, self.host + "/", "分类请求")
        items = self._parse_poster_cards(markup)
        if not items:
            items = self._parse_card_items(markup)
        return self._page_result(self._cards(items), page, 1, 100)

    def searchContent(self, key, quick, pg="1"):
        keyword = str(key or "").strip()
        page = self._to_page(pg)
        if not keyword:
            return self._page_result([], page, 1, 16)
        segments = [
            urllib.parse.quote(keyword, safe=""),
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            "",
            str(page) if page > 1 else "",
            "",
            "",
            "",
        ]
        url = "%s/search/%s.html" % (self.host, "-".join(segments))
        markup = self._fetch_ok(url, self.host + "/", "搜索请求")
        if "搜索时间间隔" in markup:
            self.net.sleep(3500)
            markup = self._fetch_ok(url, self.host + "/", "搜索请求")
            if "搜索时间间隔" in markup:
                raise ValueError("搜索过于频繁，请稍后再试")
        items = self._parse_card_items(markup)
        pagecount = self._parse_pagecount(markup, page)
        if not items:
            if "nofound" not in markup and "没有找到" not in markup:
                raise ValueError("搜索数据异常")
            return self._page_result([], page, 1, 16)
        return self._page_result(self._cards(items), page, pagecount, 16)

    def _parse_related(self, markup):
        marker = markup.find("相关推荐")
        if marker < 0:
            return []
        return self._parse_poster_cards(markup[marker:])

    def _parse_sources(self, markup, vid):
        names = []
        for match in SOURCE_NAME_RE.finditer(markup):
            names.append(_text(match.group(1)))
        marker = '<div class="module-list sort-list tab-list his-tab-list" id="panel1">'
        starts = []
        search_from = 0
        while True:
            found = markup.find(marker, search_from)
            if found < 0:
                break
            starts.append(found)
            search_from = found + len(marker)
        panels = []
        for index in range(len(starts)):
            end = len(markup)
            if index + 1 < len(starts):
                end = starts[index + 1]
            panels.append(markup[starts[index]:end])
        sources = []
        count = min(len(names), len(panels))
        for index in range(count):
            episodes = []
            seen = set()
            for match in EPISODE_RE.finditer(panels[index]):
                ep_vid = match.group(1)
                sid = match.group(2)
                nid = match.group(3)
                if ep_vid != str(vid):
                    continue
                ep_key = sid + "-" + nid
                if ep_key in seen:
                    continue
                seen.add(ep_key)
                ep_name = _clean_ep_name(match.group(4))
                if not ep_name:
                    ep_name = "第" + nid + "集"
                episodes.append(
                    {
                        "name": ep_name,
                        "value": "%s-%s-%s" % (vid, sid, nid),
                    }
                )
            if episodes:
                source_name = names[index] or ("线路" + str(index + 1))
                sources.append(
                    {
                        "name": source_name,
                        "episodes": episodes,
                    }
                )
        return sources

    def _info_value(self, markup, label):
        pattern = (
            r'module-info-item-title">'
            + re.escape(label)
            + r'：</span>\s*<div class="module-info-item-content">([\s\S]*?)</div>'
        )
        match = re.search(pattern, markup)
        if not match:
            return ""
        return _text(match.group(1))

    def _parse_actors(self, markup):
        pattern = (
            r'module-info-item-title">主演：</span>\s*'
            r'<div class="module-info-item-content">([\s\S]*?)</div>'
        )
        match = re.search(pattern, markup)
        actors = []
        if match:
            for name_match in re.finditer(r"<a [^>]*>([^<]+)</a>", match.group(1)):
                name = _text(name_match.group(1))
                if name and name not in actors:
                    actors.append(name)
        return actors

    def _build_summary(self, title, type_name, source_name, vid, synopsis, related):
        lines = []
        lines.append("🦋 蝴蝶影视交流群: @tvshare23")
        lines.append("当前主站: " + self.host)
        lines.append(BAR28)
        body = _text(synopsis)
        if body and len(body) >= 10:
            body = body.replace("导演", "")
            body = _text(body)
            lines.append(body)
            return "\n".join(lines)
        lines.append("标题：" + _text(title.replace("导演", "")))
        if type_name:
            lines.append("分类：" + type_name)
        if source_name:
            lines.append("片源：" + source_name)
        lines.append("编号：" + str(vid))
        names = []
        for item in related:
            name = _text(item.get("title", ""))
            name = name.replace("导演", "")
            name = _text(name)
            if name and name not in names:
                names.append(name)
            if len(names) >= 6:
                break
        if names:
            lines.append("相关推荐：" + "、".join(names))
        return "\n".join(lines)

    def _detail_markup(self, vid):
        url = "%s/detail/%s.html" % (self.host, vid)
        code, markup = self._fetch_page(url, self.host + "/")
        if code == 404:
            raise ValueError("未找到该影片")
        if code < 200 or code >= 300:
            raise ValueError("详情请求失败: %d" % code)
        if "module-info-heading" not in markup:
            self._clear_cookie()
            code, markup = self._fetch_page(url, self.host + "/")
            if code == 404:
                raise ValueError("未找到该影片")
            if code < 200 or code >= 300:
                raise ValueError("详情请求失败: %d" % code)
        if "module-info-heading" not in markup:
            raise ValueError("详情数据异常")
        return markup

    def _detail(self, vid):
        vid = str(vid or "").strip()
        if not vid:
            raise ValueError("缺少影片编号")
        markup = self._detail_markup(vid)
        title_match = DETAIL_TITLE_RE.search(markup)
        title = _text(title_match.group(1)) if title_match else ""
        if not title:
            raise ValueError("详情数据异常")
        poster_match = DETAIL_POSTER_RE.search(markup)
        poster = self._abs(poster_match.group(1)) if poster_match else ""
        year = ""
        area = ""
        type_id = ""
        genres = []
        tag_match = TAG_BLOCK_RE.search(markup)
        if tag_match:
            tag_block = tag_match.group(1)
            for link in TAG_LINK_RE.finditer(tag_block):
                title_attr = _text(link.group(1))
                link_type = link.group(2)
                rest = link.group(3)
                if not type_id:
                    type_id = link_type
                if re.match(r"^\d{4}$", title_attr):
                    year = title_attr
                elif rest and not rest.startswith("-"):
                    area = title_attr
            for link in GENRE_LINK_RE.finditer(tag_block):
                if not type_id:
                    type_id = link.group(1)
                genre = _text(link.group(3))
                if genre and genre not in genres:
                    genres.append(genre)
        type_name = TYPE_NAMES.get(type_id, "")
        if genres and type_name:
            type_name = type_name + " / " + " / ".join(genres)
        elif genres:
            type_name = " / ".join(genres)
        synopsis_match = SYNOPSIS_RE.search(markup)
        synopsis = _text(synopsis_match.group(1)) if synopsis_match else ""
        actors = self._parse_actors(markup)
        actors.append(BRAND_ACTOR)
        status = self._info_value(markup, "集数")
        if not status:
            status = self._info_value(markup, "连载")
        if not status:
            status = self._info_value(markup, "备注")
        if not status:
            status = self._info_value(markup, "片长")
        sources = self._parse_sources(markup, vid)
        if not sources:
            raise ValueError("未找到可播放线路")
        related = []
        for item in self._parse_related(markup):
            if item["vid"] != vid:
                related.append(item)
        main_episodes = 0
        for source in sources:
            if len(source["episodes"]) > main_episodes:
                main_episodes = len(source["episodes"])
        if related and main_episodes <= 1:
            for item in related:
                sources[0]["episodes"].append(
                    {
                        "name": _clean_ep_name(item["title"]),
                        "value": "rel:" + item["vid"],
                    }
                )
        elif related:
            episodes = []
            for item in related:
                episodes.append(
                    {
                        "name": _clean_ep_name(item["title"]),
                        "value": "rel:" + item["vid"],
                    }
                )
            sources.append(
                {
                    "name": "相关推荐",
                    "episodes": episodes,
                }
            )
        play_from = []
        play_url = []
        for index, source in enumerate(sources):
            if index == 0:
                play_from.append("蝴蝶专线")
            else:
                play_from.append(source["name"])
            parts = []
            for episode in source["episodes"]:
                parts.append("%s$%s" % (episode["name"], episode["value"]))
            play_url.append("#".join(parts))
        summary = self._build_summary(
            title,
            type_name,
            sources[0]["name"],
            vid,
            synopsis,
            related,
        )
        return {
            "vod_id": vid,
            "vod_name": title,
            "vod_pic": self._pic(poster),
            "vod_bg": poster,
            "vod_background": poster,
            "vod_banner": poster,
            "vod_actor": "，".join(actors),
            "vod_director": BRAND_DIRECTOR,
            "vod_remarks": _format_remarks(status),
            "vod_content": summary,
            "type_name": type_name,
            "vod_year": year,
            "vod_area": area,
            "vod_lang": "",
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url),
            "style": {
                "type": "rect",
                "ratio": ASPECT_RATIO,
            },
        }

    def detailContent(self, ids):
        if not ids:
            return {
                "list": [],
            }
        items = []
        try:
            for vid in ids:
                items.append(self._detail(vid))
        except Exception as error:
            return {
                "list": [],
                "msg": str(error)[:120] or "详情加载失败",
            }
        return {
            "list": items,
        }

    def _decode_mode2(self, value):
        decoded = _b64_decode_text(value)
        result = ""
        for index in range(1, len(decoded), 3):
            char = decoded[index]
            pos = STATIC_CHARS.find(char)
            if pos >= 0:
                result += STATIC_CHARS[(pos - 3) % len(STATIC_CHARS)]
            else:
                result += char
        return result

    def _decode_mode1(self, value):
        text = str(value).strip()
        text += "=" * (-len(text) % 4)
        raw = base64.b64decode(text)
        key = hashlib.md5(b"test").hexdigest().encode("ascii")
        mixed = bytes(
            [
                byte ^ key[index % len(key)]
                for index, byte in enumerate(raw)
            ]
        )
        inner = base64.b64decode(mixed).decode("utf-8", "ignore")
        parts = inner.split("/")
        if len(parts) < 3:
            raise ValueError("播放地址解码失败")
        from_list = json.loads(_b64_decode_text(parts[0]))
        to_list = json.loads(_b64_decode_text(parts[1]))
        shifted = _b64_decode_text("/".join(parts[2:]))
        result = ""
        for char in shifted:
            if char in to_list:
                pos = to_list.index(char)
                if pos < len(from_list):
                    result += from_list[pos]
                    continue
            result += char
        return result

    def _direct_result(self, media_url, media_type=""):
        url = str(media_url or "").strip()
        if not url.startswith("http://") and not url.startswith("https://"):
            return {
                "parse": 0,
                "url": "",
                "msg": "播放地址解码失败",
            }
        path = urllib.parse.urlsplit(url).path.lower()
        has_suffix = False
        for suffix in (".m3u8", ".mp4", ".flv", ".ts", ".mkv", ".mov", ".webm"):
            if path.endswith(suffix):
                has_suffix = True
                break
        if not has_suffix:
            query_keys = []
            for pair in urllib.parse.parse_qsl(
                urllib.parse.urlsplit(url).query,
                keep_blank_values=True,
            ):
                query_keys.append(pair[0].lower())
            signed = False
            for key in query_keys:
                if "signature" in key:
                    signed = True
            if not signed:
                type_text = str(media_type or "").lower()
                if "hls" in type_text or ".m3u8" in url.lower():
                    suffix = ".m3u8"
                else:
                    suffix = ".mp4"
                joiner = "&" if "?" in url else "?"
                url = url + joiner + "format=" + suffix
        return {
            "parse": 0,
            "url": url,
            "header": {
                "User-Agent": USER_AGENT,
                "Referer": self.host + "/",
                "Origin": self.host,
            },
        }

    def _resolve_play(self, vid, sid, nid):
        play_url = "%s/play/%s-%s-%s.html" % (self.host, vid, sid, nid)
        detail_url = "%s/detail/%s.html" % (self.host, vid)
        markup = self._fetch_ok(play_url, detail_url, "播放页请求")
        player_match = PLAYER_DATA_RE.search(markup)
        if not player_match:
            raise ValueError("播放数据解析失败")
        player_data = json.loads(player_match.group(1))
        player_vid = str(player_data.get("url") or "")
        if not player_vid:
            raise ValueError("播放数据解析失败")
        api_url = self.host + "/yaplay/api.php"
        referer = self.host + "/yaplay/index.php?vid=" + urllib.parse.quote(
            player_vid,
            safe="",
        )
        response = self._raw_request(
            "POST",
            api_url,
            referer,
            {
                "vid": player_vid,
            },
        )
        if response["code"] < 200 or response["code"] >= 300:
            raise ValueError("播放接口请求失败: %d" % response["code"])
        payload = json.loads(response["content"])
        data = payload.get("data") or {}
        if payload.get("code") != 200 or not data.get("url"):
            raise ValueError("播放接口无有效地址")
        mode = int(data.get("urlmode") or 0)
        if mode == 1:
            media_url = self._decode_mode1(str(data["url"]))
        elif mode == 2:
            media_url = self._decode_mode2(str(data["url"]))
        else:
            raise ValueError("未知播放地址模式")
        return self._direct_result(media_url, data.get("type", ""))

    def _resolve_related_first(self, vid):
        item = self._detail(vid)
        play_url = str(item.get("vod_play_url") or "")
        first_line = play_url.split("$$$")[0] if play_url else ""
        first_episode = first_line.split("#")[0] if first_line else ""
        if "$" not in first_episode:
            raise ValueError("相关影片暂无可用线路")
        value = first_episode.split("$", 1)[1]
        match = re.match(r"^(\d+)-(\d+)-(\d+)$", value)
        if not match:
            raise ValueError("相关影片暂无可用线路")
        return self._resolve_play(match.group(1), match.group(2), match.group(3))

    def playerContent(self, flag, id, vipFlags=None):
        value = str(id or "").strip()
        if not value:
            return {
                "parse": 0,
                "url": "",
                "msg": "缺少播放地址",
            }
        try:
            if value.startswith("rel:"):
                return self._resolve_related_first(value[4:].strip())
            match = re.match(r"^(\d+)-(\d+)-(\d+)$", value)
            if match:
                return self._resolve_play(
                    match.group(1),
                    match.group(2),
                    match.group(3),
                )
            return {
                "parse": 0,
                "url": "",
                "msg": "播放地址无效",
            }
        except Exception as error:
            return {
                "parse": 0,
                "url": "",
                "msg": str(error)[:120] or "播放解析失败",
            }

    def liveContent(self, url):
        return ""

    def proxy(self, params):
        if not isinstance(params, dict):
            return [404, "text/plain", b""]
        url = str(params.get("url") or "")
        parsed = urllib.parse.urlsplit(url)
        hostname = (parsed.hostname or "").lower()
        if parsed.scheme not in ("http", "https"):
            return [404, "text/plain", b""]
        if not hostname or hostname in ("localhost", "127.0.0.1", "::1"):
            return [404, "text/plain", b""]
        if parsed.username or parsed.password:
            return [404, "text/plain", b""]
        if parsed.port and parsed.port not in (80, 443):
            return [404, "text/plain", b""]
        if re.match(r"^\d+\.\d+\.\d+\.\d+$", hostname):
            return [404, "text/plain", b""]
        options = {
            "headers": {
                "User-Agent": USER_AGENT,
                "Referer": self.host + "/",
                "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
            },
            "timeout": TIMEOUT_MS,
            "buffer": 3,
            "redirect": 0,
        }
        try:
            response = self.net.req(url, options)
        except Exception:
            return [404, "text/plain", b""]
        if not isinstance(response, dict) or response.get("error"):
            return [404, "text/plain", b""]
        code = int(response.get("code", 0) or 0)
        raw = response.get("content", b"")
        if isinstance(raw, str):
            raw = raw.encode("utf-8", "ignore")
        if code != 200:
            return [code if 100 <= code <= 599 else 404, "text/plain", b""]
        if len(raw) > 20971520:
            return [413, "text/plain", b""]
        mime = _img_mime(raw[:16])
        if not mime:
            return [404, "text/plain", b""]
        return [200, mime, raw]

    def action(self, action):
        return {}

    def destroy(self):
        return None
