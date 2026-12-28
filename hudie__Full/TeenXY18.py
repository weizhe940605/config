# TeenXY FongMi 爬虫 v1.0.0（Pax，2026-12-26）

import html
import json
import re
import urllib.parse

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass

DEFAULT_HOST = "https://teenxy.com"
USER_AGENT = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
ASPECT_RATIO = 1.78
TIMEOUT_MS = 8000
PAGE_SIZE = 60
BAR28 = "━" * 28
BRAND_ACTOR = "🦋 TG群: @tvshare23"
BRAND_DIRECTOR = "🦋 蝴蝶影视"

CATEGORIES = [
    {
        "type_id": "new",
        "type_name": "最新",
    },
    {
        "type_id": "best",
        "type_name": "最热",
    },
    {
        "type_id": "18-19-years",
        "type_name": "18-19岁",
    },
    {
        "type_id": "amateur-porn",
        "type_name": "素人",
    },
    {
        "type_id": "skinny",
        "type_name": "骨感",
    },
    {
        "type_id": "smalltits",
        "type_name": "贫乳",
    },
    {
        "type_id": "anal",
        "type_name": "肛交",
    },
    {
        "type_id": "blowjobs",
        "type_name": "口交",
    },
    {
        "type_id": "petite",
        "type_name": "娇小",
    },
    {
        "type_id": "blonde-with-big-tits",
        "type_name": "金发",
    },
    {
        "type_id": "pov",
        "type_name": "第一视角",
    },
    {
        "type_id": "hard",
        "type_name": "重口味",
    },
    {
        "type_id": "big-cock",
        "type_name": "巨根",
    },
    {
        "type_id": "russian-porno",
        "type_name": "俄罗斯",
    },
    {
        "type_id": "female-masturbation",
        "type_name": "自慰",
    },
    {
        "type_id": "lesbians",
        "type_name": "女同",
    },
    {
        "type_id": "solo-girls",
        "type_name": "独秀",
    },
    {
        "type_id": "threesome",
        "type_name": "三人行",
    },
    {
        "type_id": "bald-pussies",
        "type_name": "白虎",
    },
    {
        "type_id": "handjobs",
        "type_name": "手交",
    },
    {
        "type_id": "babe",
        "type_name": "宝贝",
    },
    {
        "type_id": "schoolgirl",
        "type_name": "制服",
    },
    {
        "type_id": "stepsis",
        "type_name": "继妹",
    },
    {
        "type_id": "stockings",
        "type_name": "丝袜",
    },
    {
        "type_id": "naturaltits",
        "type_name": "天然巨乳",
    },
    {
        "type_id": "lingerie",
        "type_name": "内衣",
    },
    {
        "type_id": "brunette-with-big-tits",
        "type_name": "棕发",
    },
    {
        "type_id": "cute-girls",
        "type_name": "可爱",
    },
    {
        "type_id": "doggystyle",
        "type_name": "后入",
    },
    {
        "type_id": "redhead",
        "type_name": "红发",
    },
    {
        "type_id": "interracial",
        "type_name": "跨种族",
    },
    {
        "type_id": "panties",
        "type_name": "内裤",
    },
    {
        "type_id": "homemade-porn",
        "type_name": "自拍",
    },
    {
        "type_id": "latinas",
        "type_name": "拉丁",
    },
    {
        "type_id": "bigtits",
        "type_name": "巨乳",
    },
    {
        "type_id": "pussy-licking",
        "type_name": "舔穴",
    },
    {
        "type_id": "perfect-ass",
        "type_name": "美臀",
    },
    {
        "type_id": "deepthroat",
        "type_name": "深喉",
    },
    {
        "type_id": "asian-porn",
        "type_name": "亚洲",
    },
    {
        "type_id": "cumshots",
        "type_name": "射精",
    },
    {
        "type_id": "beautiful",
        "type_name": "美女",
    },
    {
        "type_id": "bustygirls",
        "type_name": "丰满",
    },
    {
        "type_id": "ebony",
        "type_name": "黑人",
    },
    {
        "type_id": "casting",
        "type_name": "试镜",
    },
    {
        "type_id": "perfect-bodies",
        "type_name": "完美身材",
    },
    {
        "type_id": "sextoys",
        "type_name": "玩具",
    },
    {
        "type_id": "fake-family",
        "type_name": "家庭",
    },
    {
        "type_id": "big-white-cock",
        "type_name": "白人巨根",
    },
    {
        "type_id": "camgirls",
        "type_name": "主播",
    },
    {
        "type_id": "riding",
        "type_name": "骑乘",
    },
    {
        "type_id": "creampie",
        "type_name": "内射",
    },
    {
        "type_id": "big-black-cock",
        "type_name": "黑人巨根",
    },
    {
        "type_id": "facials",
        "type_name": "颜射",
    },
    {
        "type_id": "outdoor",
        "type_name": "户外",
    },
    {
        "type_id": "milf",
        "type_name": "熟女",
    },
    {
        "type_id": "glasses",
        "type_name": "眼镜",
    },
    {
        "type_id": "big-ass",
        "type_name": "大屁股",
    },
    {
        "type_id": "hairy-pussies",
        "type_name": "毛茸茸",
    },
    {
        "type_id": "brutal",
        "type_name": "粗暴",
    },
    {
        "type_id": "massage",
        "type_name": "按摩",
    },
    {
        "type_id": "black-porn",
        "type_name": "黑人专区",
    },
    {
        "type_id": "missionary",
        "type_name": "传教士",
    },
]

CARD_RE = re.compile(r'<p class="item[^"]*"[^>]*>(.*?)</p>', re.S)
CARD_LINK_RE = re.compile(r'href="(?:https?://[^"/]+)?/videos/(\d+)/([a-z0-9-]+)/"')
CARD_IMG_RE = re.compile(r'<img[^>]+data-src="([^"]+)"[^>]+alt="([^"]*)"')
CARD_TITLE_RE = re.compile(r'class="title">\s*([^<]+)<')
CARD_DURATION_RE = re.compile(r'class="duration">\s*([^<]+)<')
DETAIL_TITLE_RE = re.compile(r"<h1[^>]*>([^<]+)</h1>")
DETAIL_POSTER_RE = re.compile(r'<video[^>]+poster="([^"]+)"')
DETAIL_SOURCE_RE = re.compile(r'<source src="([^"]+)"')
ACTOR_RE = re.compile(
    r'class="cs_cloud_link md_video" href="[^"]*/models/[a-z0-9-]+/">([^<]+)<'
)
GENRE_RE = re.compile(r'class="cs_cloud_link"\s*>([^<]+)<')
DETAIL_DURATION_RE = re.compile(r'class="v_duration">([^<]+)<')
TITLE_BLOCK_RE = re.compile(
    r"(?:^|\b)(?:1[0-7]\s*(?:yo|years?\s*old)|underage|preteen|child|kid)\b",
    re.I,
)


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


def _normalize_duration(value):
    text = _text(value)
    parts = text.split(":")
    if len(parts) == 2 and parts[0].isdigit() and int(parts[0]) >= 60:
        total = int(parts[0])
        hours = total // 60
        minutes = total - hours * 60
        return "%d:%02d:%s" % (hours, minutes, parts[1])
    return text


class Spider(BaseSpider):
    def __init__(self):
        try:
            super(Spider, self).__init__()
        except Exception:
            pass
        self.host = DEFAULT_HOST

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

    def _poster_url(self, value):
        raw = _text(value)
        if not raw:
            return ""
        if raw.startswith("http://") or raw.startswith("https://"):
            return raw
        kept = []
        for piece in raw.split("/"):
            if piece:
                kept.append(piece)
        if len(kept) < 2:
            return ""
        last = kept.pop()
        return "https://icdn04.teenxy.com/%s/460x230/%s.jpg" % (
            "/".join(kept),
            last,
        )

    def _pic(self, value):
        url = self._poster_url(value)
        if not url:
            return ""
        return self.proxyUrl(
            {
                "type": "img",
                "url": url,
            }
        )

    def _fetch(self, url, referer=""):
        headers = {
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        }
        if referer:
            headers["Referer"] = referer
        response = self.net.req(
            url,
            {
                "headers": headers,
                "timeout": TIMEOUT_MS,
            },
        )
        if not isinstance(response, dict) or response.get("error"):
            raise ValueError("请求失败")
        return int(response.get("code", 0) or 0), str(response.get("content") or "")

    def _fetch_ok(self, url, referer="", label="请求"):
        code, markup = self._fetch(url, referer)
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

    def _page_result(self, items, page, raw_count):
        pagecount = page + 1 if raw_count >= PAGE_SIZE else page
        if pagecount < 1:
            pagecount = 1
        return {
            "list": items,
            "page": int(page),
            "pagecount": int(pagecount),
            "limit": PAGE_SIZE,
            "total": len(items),
        }

    def _parse_cards(self, markup):
        items = []
        seen = set()
        raw_count = 0
        for match in CARD_RE.finditer(markup):
            block = match.group(1)
            link = CARD_LINK_RE.search(block)
            if not link:
                continue
            raw_count += 1
            vid = link.group(1)
            if vid in seen:
                continue
            img = CARD_IMG_RE.search(block)
            poster_raw = img.group(1) if img else ""
            title = _text(img.group(2)) if img else ""
            if not title:
                title_match = CARD_TITLE_RE.search(block)
                title = _text(title_match.group(1)) if title_match else ""
            if not title:
                continue
            if TITLE_BLOCK_RE.search(title):
                continue
            duration_match = CARD_DURATION_RE.search(block)
            duration = ""
            if duration_match:
                duration = _normalize_duration(duration_match.group(1))
            seen.add(vid)
            items.append(
                {
                    "vid": vid,
                    "title": title,
                    "poster": poster_raw,
                    "duration": duration,
                }
            )
        return items, raw_count

    def _card(self, item):
        return {
            "vod_id": item["vid"],
            "vod_name": item["title"],
            "vod_pic": self._pic(item.get("poster", "")),
            "vod_remarks": _format_remarks(item.get("duration", "")),
            "style": {
                "type": "rect",
                "ratio": ASPECT_RATIO,
            },
        }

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
            for item in CATEGORIES:
                type_id = item["type_id"]
                if type_id in ("new", "best"):
                    continue
                filters[type_id] = [
                    {
                        "key": "sort",
                        "name": "排序",
                        "init": "best",
                        "value": [
                            {
                                "n": "最热",
                                "v": "best",
                            },
                            {
                                "n": "最新",
                                "v": "new",
                            },
                        ],
                    }
                ]
            result["filters"] = filters
        return result

    def homeVideoContent(self):
        markup = self._fetch_ok(self.host + "/", self.host + "/", "首页请求")
        items, raw_count = self._parse_cards(markup)
        if not items:
            raise ValueError("首页无内容")
        return self._page_result(self._cards(items[:30]), 1, 0)

    def categoryContent(self, tid, pg, filter, extend):
        type_id = str(tid or "").strip()
        page = self._to_page(pg)
        known = False
        for item in CATEGORIES:
            if item["type_id"] == type_id:
                known = True
                break
        if not known:
            raise ValueError("Unknown category")
        sort = ""
        if isinstance(extend, dict):
            sort = str(extend.get("sort") or "").strip()
        url = "%s/%s/" % (self.host, type_id)
        if type_id not in ("new", "best") and sort == "new":
            url = url + "new/"
        if page > 1:
            url = "%s%d/" % (url, page)
        markup = self._fetch_ok(url, self.host + "/", "分类请求")
        items, raw_count = self._parse_cards(markup)
        return self._page_result(self._cards(items), page, raw_count)

    def searchContent(self, key, quick, pg="1"):
        keyword = str(key or "").strip()
        page = self._to_page(pg)
        if not keyword:
            return self._page_result([], page, 0)
        url = "%s/search/%s/" % (
            self.host,
            urllib.parse.quote(keyword, safe=""),
        )
        if page > 1:
            url = "%s%d/" % (url, page)
        markup = self._fetch_ok(url, self.host + "/", "搜索请求")
        if "404 Not Found" in markup:
            return self._page_result([], page, 0)
        items, raw_count = self._parse_cards(markup)
        return self._page_result(self._cards(items), page, raw_count)

    def _detail_url(self, vid):
        return "%s/videos/%s/x/" % (self.host, vid)

    def _parse_related(self, markup, self_id):
        marker = markup.find("Related Videos")
        if marker < 0:
            return []
        items, raw_count = self._parse_cards(markup[marker:])
        related = []
        for item in items:
            if item["vid"] != self_id:
                related.append(item)
        return related

    def _build_summary(self, title, genres, vid, related):
        lines = []
        lines.append("🦋 蝴蝶影视交流群: @tvshare23")
        lines.append("当前主站: " + self.host)
        lines.append(BAR28)
        lines.append("标题：" + _text(title.replace("导演", "")))
        if genres:
            lines.append("分类：" + "、".join(genres))
        lines.append("片源：TeenXY")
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

    def _detail(self, vid):
        vid = str(vid or "").strip()
        if not vid or not vid.isdigit():
            raise ValueError("缺少影片编号")
        url = self._detail_url(vid)
        markup = self._fetch_ok(url, self.host + "/", "详情请求")
        title_match = DETAIL_TITLE_RE.search(markup)
        title = _text(title_match.group(1)) if title_match else ""
        if not title or "<source" not in markup:
            raise ValueError("详情数据异常")
        poster = ""
        poster_match = DETAIL_POSTER_RE.search(markup)
        if poster_match:
            poster = self._poster_url(poster_match.group(1))
        actors = []
        for match in ACTOR_RE.finditer(markup):
            name = _text(match.group(1))
            if name and name not in actors:
                actors.append(name)
        actors.append(BRAND_ACTOR)
        genres = []
        for match in GENRE_RE.finditer(markup):
            name = _text(match.group(1))
            if name and name not in genres:
                genres.append(name)
        status = ""
        duration_match = DETAIL_DURATION_RE.search(markup)
        if duration_match:
            status = _normalize_duration(duration_match.group(1))
        related = self._parse_related(markup, vid)
        episodes = ["播放$%s" % vid]
        for item in related:
            episodes.append(
                "%s$rel:%s" % (_clean_ep_name(item["title"]), item["vid"])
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
            "vod_content": self._build_summary(title, genres, vid, related),
            "type_name": " / ".join(genres),
            "vod_year": "",
            "vod_area": "",
            "vod_lang": "",
            "vod_play_from": "蝴蝶专线",
            "vod_play_url": "#".join(episodes),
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

    def _resolve_play(self, vid):
        vid = str(vid or "").strip()
        if not vid or not vid.isdigit():
            raise ValueError("缺少影片编号")
        url = self._detail_url(vid)
        markup = self._fetch_ok(url, self.host + "/", "详情请求")
        source_match = DETAIL_SOURCE_RE.search(markup)
        if not source_match or not source_match.group(1):
            raise ValueError("未找到可播放线路")
        play_url = self._abs(html.unescape(source_match.group(1)))
        if not play_url.startswith("http://") and not play_url.startswith("https://"):
            raise ValueError("播放地址无效")
        joiner = "&" if "?" in play_url else "?"
        play_url = play_url + joiner + "format=.m3u8"
        return {
            "parse": 0,
            "url": play_url,
            "header": {
                "User-Agent": USER_AGENT,
                "Referer": url,
                "Origin": self.host,
            },
        }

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
                return self._resolve_play(value[4:].strip())
            if value.isdigit():
                return self._resolve_play(value)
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
