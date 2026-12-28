# HQ听书 FongMi 爬虫 v1.0.0（Roman，2026-12-20）
import json
import re
from urllib.parse import quote

from lxml import etree

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass


DEFAULT_HOST = "https://reader.hqread.cc"
BRAND_NAME = "蝴蝶影视"
UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/17.0 Mobile/15E148 Safari/604.1"
)
TIMEOUT_MS = 8000
SEARCH_PAGE_SIZE = 18
CATEGORY_LIMIT = 100
RANGE_SIZE = 30
RANGE_BATCH = 8
MAX_EPISODES = 10000
CATEGORIES = [
    {"type_id": "17", "type_name": "广播剧"},
    {"type_id": "21", "type_name": "单田芳"},
    {"type_id": "23", "type_name": "官场商战"},
    {"type_id": "25", "type_name": "武侠小说"},
    {"type_id": "27", "type_name": "言情通俗"},
    {"type_id": "29", "type_name": "历史军事"},
    {"type_id": "31", "type_name": "刑侦反腐"},
    {"type_id": "33", "type_name": "其他评书"},
    {"type_id": "35", "type_name": "广播剧"},
    {"type_id": "37", "type_name": "听书"},
    {"type_id": "38", "type_name": "未分类"},
    {"type_id": "39", "type_name": "恐怖惊悚"},
    {"type_id": "40", "type_name": "百家讲坛"},
    {"type_id": "41", "type_name": "相声小品"},
    {"type_id": "42", "type_name": "有声文学"},
    {"type_id": "43", "type_name": "童话寓言"},
    {"type_id": "44", "type_name": "亲子教育"},
    {"type_id": "45", "type_name": "人物纪实"},
    {"type_id": "46", "type_name": "仙侠修仙"},
    {"type_id": "47", "type_name": "都市现代"},
    {"type_id": "48", "type_name": "古代言情"},
    {"type_id": "49", "type_name": "女生爱听"},
    {"type_id": "50", "type_name": "历史架空"},
    {"type_id": "51", "type_name": "悬疑灵异"},
    {"type_id": "52", "type_name": "末世"},
    {"type_id": "53", "type_name": "脱口秀"},
    {"type_id": "54", "type_name": "耽美"},
    {"type_id": "1", "type_name": "评书"},
    {"type_id": "3", "type_name": "悬疑"},
    {"type_id": "5", "type_name": "科幻"},
    {"type_id": "7", "type_name": "历史"},
    {"type_id": "9", "type_name": "言情"},
    {"type_id": "11", "type_name": "儿童"},
    {"type_id": "13", "type_name": "有声小说"}
]


def _clean(value):
    text = str(value or "")
    text = text.replace("━", " ")
    return re.sub(r"\s+", " ", text).strip()


def _remarks(meta):
    text = _clean(meta)
    if text:
        return "%s | %s" % (BRAND_NAME, text)
    return BRAND_NAME


def _ep_name(value):
    text = _clean(value)
    text = text.replace("$", "_")
    text = text.replace("#", "_")
    return text


def _class_xpath(tag, class_name):
    return (
        '//%s[contains(concat(" ", '
        'normalize-space(@class), " "), " %s ")]'
        % (tag, class_name)
    )


class Spider(BaseSpider):
    def __init__(self):
        super(Spider, self).__init__()
        self.siteUrl = DEFAULT_HOST
        self.options = {}

    def init(self, extend=""):
        if isinstance(extend, dict):
            self.options = extend
        elif extend:
            text = str(extend).strip()
            if text.startswith("http"):
                self.options = {"host": text}
            else:
                try:
                    parsed = json.loads(text)
                except Exception:
                    parsed = {}
                self.options = parsed if isinstance(parsed, dict) else {}
        host = str(self.options.get("host") or "").strip()
        if host.startswith("http"):
            self.siteUrl = host.rstrip("/")
        return None

    def isVideoFormat(self, url):
        low = str(url or "").lower()
        path = low.split("?")[0]
        return path.endswith(
            (
                ".m3u8",
                ".mp4",
                ".mp3",
                ".m4a",
                ".aac",
                ".wav",
                ".ogg",
                ".flac"
            )
        )

    def manualVideoCheck(self):
        return False

    def destroy(self):
        self.options = {}
        return None

    def _headers(self, referer):
        return {
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": referer or (self.siteUrl + "/audio")
        }

    def _req(self, url, referer=""):
        options = {
            "headers": self._headers(referer),
            "timeout": TIMEOUT_MS
        }
        last_error = None
        for _attempt in range(2):
            try:
                resp = self.net.req(url, options)
            except Exception as error:
                last_error = error
                continue
            if resp.get("error"):
                last_error = RuntimeError(str(resp.get("error")))
                continue
            return resp
        raise RuntimeError(
            "站方请求失败: %s (%s)" % (url, last_error)
        )

    def _resp_html(self, resp, url):
        code = resp.get("code") or 0
        if code == 404:
            error = RuntimeError("站方返回 404: " + url)
            error.status = 404
            raise error
        if code < 200 or code >= 400:
            raise RuntimeError(
                "站方请求失败 HTTP %s: %s" % (code, url)
            )
        content = resp.get("content") or ""
        if isinstance(content, bytes):
            content = content.decode("utf-8", "ignore")
        return content

    def _fetch_html(self, path, referer=""):
        url = path if path.startswith("http") else self.siteUrl + path
        resp = self._req(url, referer)
        return self._resp_html(resp, url)

    def _page_num(self, pg):
        try:
            page = int(pg)
        except Exception:
            page = 1
        if page < 1:
            page = 1
        return page

    def _absolute(self, url):
        value = _clean(url).replace("&amp;", "&")
        if not value or "placeholder" in value:
            return ""
        if value.startswith("http://") or value.startswith("https://"):
            return value
        if value.startswith("//"):
            return "https:" + value
        if value.startswith("/"):
            return self.siteUrl + value
        return self.siteUrl + "/" + value

    def _card(self, vod_id, title, poster, note):
        return {
            "vod_id": vod_id,
            "vod_name": title,
            "vod_pic": poster,
            "vod_remarks": _remarks(note),
            "style": {
                "type": "rect",
                "ratio": 1.0
            }
        }

    def _node_text(self, node):
        return _clean("".join(node.itertext()))

    def _first_text(self, node, xpath):
        nodes = node.xpath(xpath)
        if nodes:
            return self._node_text(nodes[0])
        return ""

    def _poster_of(self, anchor):
        img_nodes = anchor.xpath(".//img[@data-src]")
        if img_nodes:
            return self._absolute(img_nodes[0].get("data-src") or "")
        img_nodes = anchor.xpath(".//img[@src]")
        if img_nodes:
            return self._absolute(img_nodes[0].get("src") or "")
        return ""

    def _book_id_of(self, anchor):
        href = str(anchor.get("href") or "")
        match = re.search(r"/audio/(\d+)\.html", href)
        if match:
            return match.group(1)
        return ""

    def _parse_cards(self, root, class_name, kind):
        items = []
        raw_count = 0
        seen = set()
        if root is None:
            return items, raw_count
        anchors = root.xpath(_class_xpath("a", class_name))
        for anchor in anchors:
            vod_id = self._book_id_of(anchor)
            if not vod_id:
                continue
            raw_count += 1
            if vod_id in seen:
                continue
            title = _clean(anchor.get("title") or "")
            if not title:
                title = self._first_text(anchor, ".//b")
            if not title:
                title = self._first_text(anchor, ".//h3")
            if not title:
                continue
            seen.add(vod_id)
            note_parts = []
            if kind == "home_card":
                count = self._first_text(
                    anchor,
                    _class_xpath("span", "audio-card__count").replace(
                        "//span", ".//span", 1
                    )
                )
                narrator = self._first_text(anchor, ".//p")
                if count:
                    note_parts.append(count)
                if narrator:
                    note_parts.append(narrator)
            elif kind == "home_row":
                meta = self._first_text(
                    anchor,
                    _class_xpath("span", "audio-row__meta").replace(
                        "//span", ".//span", 1
                    )
                )
                small = self._first_text(anchor, ".//small")
                if meta:
                    note_parts.append(meta)
                if small:
                    note_parts.append(small)
            elif kind == "category":
                meta = self._first_text(anchor, ".//em")
                narrator = self._first_text(anchor, ".//small")
                if meta:
                    note_parts.append(meta)
                if narrator:
                    note_parts.append(narrator)
            elif kind == "search":
                count = self._first_text(anchor, ".//span")
                narrator = self._first_text(anchor, ".//p")
                if count:
                    note_parts.append(count)
                if narrator:
                    note_parts.append(narrator)
            items.append(
                self._card(
                    vod_id,
                    title,
                    self._poster_of(anchor),
                    " · ".join(note_parts)
                )
            )
        return items, raw_count

    def homeContent(self, filter):
        classes = []
        for category in CATEGORIES:
            classes.append({
                "type_id": category["type_id"],
                "type_name": category["type_name"]
            })
        return {"class": classes}

    def homeVideoContent(self):
        html_text = self._fetch_html("/audio")
        root = etree.HTML(html_text)
        cards, _raw_cards = self._parse_cards(
            root, "audio-card", "home_card"
        )
        rows, _raw_rows = self._parse_cards(
            root, "audio-row", "home_row"
        )
        items = []
        seen = set()
        for item in cards + rows:
            if item["vod_id"] in seen:
                continue
            seen.add(item["vod_id"])
            items.append(item)
        if not items:
            raise RuntimeError("站方听书首页未解析到推荐作品")
        return {"list": items}

    def categoryContent(self, tid, pg, filter, extend):
        page = self._page_num(pg)
        category_id = str(tid or "").strip()
        found = None
        for category in CATEGORIES:
            if category["type_id"] == category_id:
                found = category
        if found is None:
            raise RuntimeError("未知分类: " + category_id)
        if page > 1:
            return {
                "list": [],
                "page": page,
                "pagecount": 1,
                "limit": CATEGORY_LIMIT,
                "total": 0
            }
        html_text = self._fetch_html(
            "/audio/category/" + category_id
        )
        root = etree.HTML(html_text)
        items, _raw_count = self._parse_cards(
            root, "audio-category-work", "category"
        )
        return {
            "list": items,
            "page": 1,
            "pagecount": 1,
            "limit": len(items) if items else CATEGORY_LIMIT,
            "total": len(items)
        }

    def searchContent(self, key, quick, pg="1"):
        page = self._page_num(pg)
        keyword = str(key or "").strip()
        if not keyword:
            return {
                "list": [],
                "page": page,
                "pagecount": 1,
                "limit": SEARCH_PAGE_SIZE,
                "total": 0
            }
        if page > 1:
            path = "/audio/search/%s/%s" % (
                quote(keyword, safe=""),
                page
            )
        else:
            path = "/audio/search?key=" + quote(keyword, safe="")
        html_text = self._fetch_html(path)
        root = etree.HTML(html_text)
        items, raw_count = self._parse_cards(
            root, "audio-search-card", "search"
        )
        if not raw_count:
            return {
                "list": [],
                "page": page,
                "pagecount": 1,
                "limit": SEARCH_PAGE_SIZE,
                "total": 0
            }
        if raw_count >= SEARCH_PAGE_SIZE:
            total = page * SEARCH_PAGE_SIZE
            pagecount = page + 1
        else:
            total = (page - 1) * SEARCH_PAGE_SIZE + len(items)
            pagecount = page
        return {
            "list": items,
            "page": page,
            "pagecount": pagecount,
            "limit": SEARCH_PAGE_SIZE,
            "total": total
        }

    def _summary_element(self, value):
        return _clean(value).replace("导演", "导·演").strip()

    def _summary_banned(self, body):
        if re.search(
            r"已为您解析汇聚|专线直连"
            r"|共\s*\d+\s*(集|部|首|期|个片段)|已解析汇聚",
            body
        ):
            return True
        if re.match(r"^导演[:：]", body):
            return True
        if "━" in body:
            return True
        return False

    def _build_summary(self, real_intro, structured):
        body = ""
        cleaned = self._summary_element(real_intro)
        if cleaned and not self._summary_banned(cleaned):
            body = cleaned
        else:
            elements = []
            for part in structured:
                element = self._summary_element(part)
                if element:
                    elements.append(element)
            while elements:
                joined = " · ".join(elements)
                if not self._summary_banned(joined):
                    body = joined
                    break
                elements.pop()
        separator = ""
        for _ in range(28):
            separator += "━"
        lines = [
            "🦋 蝴蝶影视交流群: @tvshare23",
            "当前主站: " + self.siteUrl,
            separator
        ]
        if body:
            lines.append(body)
        return "\n".join(lines)

    def _parse_episodes(self, html_text):
        episodes = []
        if not html_text:
            return episodes
        root = etree.HTML(html_text)
        if root is None:
            return episodes
        anchors = root.xpath(_class_xpath("a", "episode"))
        for anchor in anchors:
            href = str(anchor.get("href") or "")
            match = re.search(r"/audio/play/(\d+)", href)
            if not match:
                continue
            play_id = match.group(1)
            label = self._node_text(anchor)
            if not label:
                continue
            episode_title = _clean(anchor.get("title") or "")
            if episode_title:
                name = label + " · " + episode_title
            else:
                name = label
            episodes.append({
                "name": _ep_name(name),
                "value": "play_" + play_id
            })
        return episodes

    def _parse_related(self, root, vod_id):
        related = []
        seen = set()
        if root is None:
            return related
        anchors = root.xpath(
            _class_xpath("div", "related") + "//a"
        )
        for anchor in anchors:
            book_id = self._book_id_of(anchor)
            if not book_id or book_id == vod_id:
                continue
            if book_id in seen:
                continue
            title = self._first_text(anchor, ".//span")
            if not title:
                img_nodes = anchor.xpath(".//img[@alt]")
                if img_nodes:
                    title = _clean(img_nodes[0].get("alt") or "")
            if not title:
                continue
            seen.add(book_id)
            related.append({
                "name": _ep_name(title),
                "value": book_id
            })
        return related

    def _fetch_ranges(self, vod_id, range_count):
        requests = []
        range_numbers = []
        for range_no in range(2, range_count + 1):
            url = "%s/audio/%s.html?range=%s" % (
                self.siteUrl,
                vod_id,
                range_no
            )
            range_numbers.append(range_no)
            requests.append({
                "url": url,
                "options": {
                    "headers": self._headers(
                        self.siteUrl + "/audio"
                    ),
                    "timeout": TIMEOUT_MS
                }
            })
        responses = self.net.batch(requests, RANGE_BATCH)
        pages = {}
        for index in range(len(range_numbers)):
            range_no = range_numbers[index]
            resp = responses[index] if index < len(responses) else None
            html_text = ""
            if resp is not None and not resp.get("error"):
                try:
                    html_text = self._resp_html(
                        resp, requests[index]["url"]
                    )
                except RuntimeError:
                    html_text = ""
            if not html_text:
                html_text = self._fetch_html(
                    "/audio/%s.html?range=%s" % (vod_id, range_no)
                )
            pages[range_no] = html_text
        return pages

    def _notice_vod(self, vod_id, title, body, note):
        return {
            "vod_id": vod_id,
            "vod_name": title,
            "vod_pic": "",
            "vod_bg": "",
            "vod_background": "",
            "vod_banner": "",
            "vod_remarks": _remarks(note),
            "vod_actor": "",
            "vod_director": "",
            "vod_content": self._build_summary("", [body]),
            "vod_play_from": "正片",
            "vod_play_url": "%s$notice_%s" % (
                _ep_name(title),
                vod_id
            )
        }

    def _detail(self, video_id):
        vod_id = str(video_id or "").strip()
        if not re.match(r"^\d+$", vod_id):
            raise ValueError(
                "detail 缺少有效 vod_id: " + vod_id
            )
        detail_path = "/audio/%s.html" % vod_id
        try:
            html_text = self._fetch_html(detail_path)
        except RuntimeError as error:
            if getattr(error, "status", 0) == 404:
                vod = self._notice_vod(
                    vod_id,
                    "作品不存在",
                    "站方页面不存在",
                    "作品不存在"
                )
                return {"list": [vod]}
            raise
        root = etree.HTML(html_text)
        if root is None:
            raise RuntimeError(
                "站方详情数据异常（页面为空）: " + vod_id
            )
        title = self._first_text(
            root,
            _class_xpath("div", "audio-info") + "//h1"
        )
        if not title:
            raise RuntimeError(
                "站方详情数据异常（标题缺失）: " + vod_id
            )
        poster = ""
        cover_nodes = root.xpath(
            _class_xpath("img", "audio-cover")
        )
        if cover_nodes:
            poster = self._absolute(
                cover_nodes[0].get("src") or ""
            )
        author = ""
        narrator = ""
        state = ""
        total_episodes = 0
        info_nodes = root.xpath(
            _class_xpath("div", "audio-info") + "//p"
        )
        for node in info_nodes:
            text = self._node_text(node)
            if text.startswith("作者："):
                author = _clean(text[len("作者："):])
            elif text.startswith("播音："):
                narrator = _clean(text[len("播音："):])
            else:
                meta_match = re.match(
                    r"^(连载|完结) · 共 (\d+) 集",
                    text
                )
                if meta_match:
                    state = meta_match.group(1)
                    total_episodes = int(meta_match.group(2))
        intro = self._first_text(
            root, '//div[@id="desc"]'
        )
        episodes = self._parse_episodes(html_text)
        capped_total = min(total_episodes, MAX_EPISODES)
        range_count = 0
        if capped_total > 0:
            range_count = (
                (capped_total + RANGE_SIZE - 1) // RANGE_SIZE
            )
        if range_count > 1:
            pages = self._fetch_ranges(vod_id, range_count)
            for range_no in range(2, range_count + 1):
                range_episodes = self._parse_episodes(
                    pages.get(range_no) or ""
                )
                if not range_episodes:
                    raise RuntimeError(
                        "选集分组解析为空: %s range=%s"
                        % (vod_id, range_no)
                    )
                episodes.extend(range_episodes)
        if capped_total > 0 and len(episodes) < capped_total:
            raise RuntimeError(
                "选集组装不完整: 期望 %s 集，实际 %s 集"
                % (capped_total, len(episodes))
            )
        if len(episodes) > MAX_EPISODES:
            episodes = episodes[:MAX_EPISODES]
        related = self._parse_related(root, vod_id)
        sources = []
        if episodes and len(episodes) == 1 and related:
            episodes[0]["name"] = _ep_name(title)
            episodes.extend(related)
            sources.append({
                "name": "正片",
                "episodes": episodes
            })
        elif episodes:
            sources.append({
                "name": "正片",
                "episodes": episodes
            })
            if related:
                sources.append({
                    "name": "相关推荐",
                    "episodes": related
                })
        elif related:
            sources.append({
                "name": "相关推荐",
                "episodes": related
            })
        else:
            sources.append({
                "name": "正片",
                "episodes": [{
                    "name": _ep_name(title),
                    "value": "notice_" + vod_id
                }]
            })
        play_from = []
        play_url = []
        for source in sources:
            play_from.append(source["name"])
            parts = []
            for episode in source["episodes"]:
                parts.append(
                    "%s$%s" % (episode["name"], episode["value"])
                )
            play_url.append("#".join(parts))
        structured = []
        if narrator:
            structured.append("播音 " + narrator)
        if author and author != "佚名":
            structured.append("作者 " + author)
        if state:
            structured.append(state)
        if related:
            related_names = []
            for episode in related[:6]:
                related_names.append(episode["name"])
            structured.append(
                "相关推荐 " + "、".join(related_names)
            )
        vod = {
            "vod_id": vod_id,
            "vod_name": title,
            "vod_pic": poster,
            "vod_bg": poster,
            "vod_background": poster,
            "vod_banner": poster,
            "vod_remarks": _remarks(state),
            "vod_actor": narrator,
            "vod_director": "",
            "vod_content": self._build_summary(
                intro,
                structured
            ),
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url)
        }
        return {"list": [vod]}

    def detailContent(self, ids):
        if not ids:
            return {"list": []}
        try:
            responses = [
                self._detail(video_id) for video_id in ids
            ]
        except Exception as error:
            return {"list": [], "msg": str(error)}
        merged = []
        for response in responses:
            merged.extend(response.get("list", []))
        result = dict(responses[0])
        result["list"] = merged
        return result

    def _play_page(self, play_id):
        play_path = "/audio/play/" + play_id
        try:
            html_text = self._fetch_html(play_path)
        except RuntimeError as error:
            if getattr(error, "status", 0) == 404:
                raise RuntimeError(
                    "选集不存在（站方返回 404）: " + play_id
                )
            raise
        root = etree.HTML(html_text)
        audio_url = ""
        if root is not None:
            audio_nodes = root.xpath("//audio[@src]")
            if audio_nodes:
                audio_url = self._absolute(
                    audio_nodes[0].get("src") or ""
                )
        if not audio_url:
            raise RuntimeError(
                "播放页未解析到音频直链: " + play_id
            )
        path_part = audio_url.split("?")[0].lower()
        has_suffix = path_part.endswith(
            (
                ".m3u8",
                ".mp4",
                ".mp3",
                ".m4a",
                ".aac",
                ".wav",
                ".ogg",
                ".flac"
            )
        )
        if not has_suffix:
            separator = "&" if "?" in audio_url else "?"
            audio_url = audio_url + separator + "format=.mp4"
        return {
            "parse": 0,
            "url": audio_url,
            "header": {
                "User-Agent": UA,
                "Referer": self.siteUrl + play_path
            }
        }

    def _related_first_play(self, book_id):
        detail_path = "/audio/%s.html" % book_id
        try:
            html_text = self._fetch_html(detail_path)
        except RuntimeError as error:
            if getattr(error, "status", 0) == 404:
                raise RuntimeError(
                    "相关推荐作品不存在（站方返回 404）: "
                    + book_id
                )
            raise
        episodes = self._parse_episodes(html_text)
        if not episodes:
            raise RuntimeError(
                "相关推荐作品暂无可播选集: " + book_id
            )
        first_value = episodes[0]["value"]
        play_id = first_value[len("play_"):]
        return self._play_page(play_id)

    def playerContent(self, flag, id, vipFlags):
        if not isinstance(vipFlags, list):
            vipFlags = []
        value = str(id or "").strip()
        if value.startswith("notice_"):
            return {
                "parse": 0,
                "url": "",
                "msg": "站方暂无可播选集，请稍后再试"
            }
        play_match = re.match(r"^play_(\d+)$", value)
        if play_match:
            return self._play_page(play_match.group(1))
        if re.match(r"^\d+$", value):
            return self._related_first_play(value)
        raise ValueError(
            "playerContent 缺少有效播放值: " + value
        )

    def action(self, action):
        return {"msg": "ok"}

    def liveContent(self, url=""):
        return ""

    def proxy(self, params):
        return [404, "text/plain; charset=utf-8", "Proxy not configured"]
