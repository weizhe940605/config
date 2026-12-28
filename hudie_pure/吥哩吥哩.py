# 吥哩吥哩 FongMi 爬虫 v1.0.1（Roman，2026-12-20）
import base64
import json
import re
from urllib.parse import quote
from urllib.parse import unquote

from lxml import etree

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass


DEFAULT_HOST = "https://www.blbl.tv"
BRAND_NAME = "蝴蝶影视"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/128.0.0.0 Safari/537.36"
)
TIMEOUT_MS = 8000
SEARCH_PAGE_SIZE = 16
CATEGORIES = [
    {
        "type_id": "23",
        "type_name": "日漫",
        "path": "/index.php/vod/type/id/23.html"
    },
    {
        "type_id": "2",
        "type_name": "国漫",
        "path": "/index.php/vod/type/id/2.html"
    },
    {
        "type_id": "22",
        "type_name": "欧美动漫",
        "path": "/index.php/vod/type/id/22.html"
    },
    {
        "type_id": "21",
        "type_name": "动漫剧场",
        "path": "/index.php/vod/type/id/21.html"
    },
    {
        "type_id": "label-new",
        "type_name": "今日更新",
        "path": "/index.php/label/new.html"
    }
]
CODE_PLAYER_BASE = {
    "dm295": "https://jx.cilicili.cc/player/?url=",
    "ACG": "https://jx.cilicili.cc/player/?url=",
    "ttdm": "https://jx.cilicili.cc/player/?url=",
    "cycp": "https://player.cycanime.com/?url=",
    "heimuer": "https://jx.dilidili.ink/player/?url="
}
DIRECT_PLAYER_FROM = (
    "dyttm3u8",
    "lzm3u8",
    "ffm3u8",
    "1080zyk"
)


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
        if ".m3u8" in low:
            return True
        path = low.split("?")[0]
        return path.endswith(
            (".mp4", ".mkv", ".flv", ".ts", ".mpd")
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
            "Referer": referer or (self.siteUrl + "/")
        }

    def _req(self, url, referer=""):
        options = {
            "headers": self._headers(referer),
            "timeout": TIMEOUT_MS
        }
        last_error = None
        for attempt in range(2):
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

    def _fetch_html(self, path, referer=""):
        url = path if path.startswith("http") else self.siteUrl + path
        resp = self._req(url, referer)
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

    def _page_num(self, pg):
        try:
            page = int(pg)
        except Exception:
            page = 1
        if page < 1:
            page = 1
        return page

    def _card(self, vod_id, title, poster, note):
        return {
            "vod_id": vod_id,
            "vod_name": title,
            "vod_pic": poster,
            "vod_remarks": _remarks(note),
            "style": {
                "type": "rect",
                "ratio": 0.75
            }
        }

    def _parse_poster_cards(self, html_text):
        items = []
        raw_count = 0
        if not html_text:
            return items, raw_count
        root = etree.HTML(html_text)
        if root is None:
            return items, raw_count
        seen = set()
        anchors = root.xpath(
            '//a[contains(@class, "module-poster-item")]'
        )
        for anchor in anchors:
            href = str(anchor.get("href") or "")
            match = re.search(
                r"/vod/detail/id/(\d+)\.html",
                href
            )
            if not match:
                continue
            raw_count += 1
            vod_id = match.group(1)
            if vod_id in seen:
                continue
            title = _clean(anchor.get("title") or "")
            if not title:
                continue
            seen.add(vod_id)
            note = ""
            note_nodes = anchor.xpath(
                './/div[contains(@class, "module-item-note")]'
            )
            if note_nodes:
                note = _clean("".join(note_nodes[0].itertext()))
            poster = ""
            img_nodes = anchor.xpath(".//img[@data-original]")
            if img_nodes:
                poster = _clean(
                    img_nodes[0].get("data-original") or ""
                ).replace("&amp;", "&")
            if not poster.startswith("http"):
                poster = ""
            items.append(
                self._card(vod_id, title, poster, note)
            )
        return items, raw_count

    def _parse_search_cards(self, html_text):
        items = []
        raw_count = 0
        if not html_text:
            return items, raw_count
        root = etree.HTML(html_text)
        if root is None:
            return items, raw_count
        seen = set()
        cards = root.xpath(
            '//div[contains(concat(" ", '
            'normalize-space(@class), " "), '
            '" module-card-item ")]'
            '[.//a[contains(concat(" ", '
            'normalize-space(@class), " "), '
            '" module-card-item-poster ")]]'
        )
        for card in cards:
            poster_links = card.xpath(
                './/a[contains(concat(" ", '
                'normalize-space(@class), " "), '
                '" module-card-item-poster ")]'
            )
            if not poster_links:
                continue
            href = str(poster_links[0].get("href") or "")
            match = re.search(
                r"/vod/detail/id/(\d+)\.html",
                href
            )
            if not match:
                continue
            raw_count += 1
            vod_id = match.group(1)
            if vod_id in seen:
                continue
            title = ""
            title_nodes = card.xpath(
                './/div[contains(concat(" ", '
                'normalize-space(@class), " "), '
                '" module-card-item-title ")]'
                "//strong"
            )
            if title_nodes:
                title = _clean("".join(title_nodes[0].itertext()))
            if not title:
                continue
            seen.add(vod_id)
            note = ""
            note_nodes = card.xpath(
                './/div[contains(@class, "module-item-note")]'
            )
            if note_nodes:
                note = _clean("".join(note_nodes[0].itertext()))
            poster = ""
            img_nodes = card.xpath(".//img[@data-original]")
            if img_nodes:
                poster = _clean(
                    img_nodes[0].get("data-original") or ""
                ).replace("&amp;", "&")
            if not poster.startswith("http"):
                poster = ""
            items.append(
                self._card(vod_id, title, poster, note)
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
        html_text = self._fetch_html("/")
        items, _raw_count = self._parse_poster_cards(html_text)
        if not items:
            raise RuntimeError("站方首页未解析到影片卡片")
        return {"list": items[:24]}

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
                "limit": SEARCH_PAGE_SIZE,
                "total": 0
            }
        html_text = self._fetch_html(found["path"])
        items, _raw_count = self._parse_poster_cards(html_text)
        if not items:
            raise RuntimeError(
                "站方分类页未解析到影片卡片: "
                + found["type_name"]
            )
        return {
            "list": items,
            "page": 1,
            "pagecount": 1,
            "limit": len(items),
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
            path = "/index.php/vod/search/wd/%s/page/%s.html" % (
                quote(keyword, safe=""),
                page
            )
        else:
            path = "/index.php/vod/search/wd/%s.html" % quote(
                keyword,
                safe=""
            )
        try:
            html_text = self._fetch_html(path)
        except RuntimeError as error:
            if getattr(error, "status", 0) == 404 and page > 1:
                return {
                    "list": [],
                    "page": page,
                    "pagecount": 1,
                    "limit": SEARCH_PAGE_SIZE,
                    "total": 0
                }
            raise
        items, raw_count = self._parse_search_cards(html_text)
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

    def _parse_sources(self, root, vod_id):
        tab_names = []
        tab_nodes = root.xpath("//*[@data-dropdown-value]")
        for node in tab_nodes:
            tab_names.append(
                _clean(node.get("data-dropdown-value") or "")
            )
        panels = root.xpath(
            '//div[contains(@class, "module-list")]'
            '[contains(@class, "tab-list")]'
        )
        sources = []
        for panel in panels:
            episodes = []
            seen = set()
            sid_value = ""
            links = panel.xpath(
                './/a[contains(@class, "module-play-list-link")]'
            )
            for link in links:
                href = str(link.get("href") or "")
                match = re.search(
                    r"/vod/play/id/\d+/sid/(\d+)/nid/(\d+)\.html",
                    href
                )
                if not match:
                    continue
                sid = match.group(1)
                nid = match.group(2)
                key = sid + "-" + nid
                if key in seen:
                    continue
                seen.add(key)
                sid_value = sid
                name = _ep_name("".join(link.itertext()))
                if not name:
                    name = "第%s集" % nid
                episodes.append({
                    "name": name,
                    "value": "%s_%s_%s" % (vod_id, sid, nid)
                })
            if not episodes:
                continue
            index = len(sources)
            line_name = ""
            if index < len(tab_names):
                line_name = tab_names[index]
            if not line_name:
                line_name = "线路" + sid_value
            sources.append({
                "name": _ep_name(line_name),
                "episodes": episodes
            })
        return sources

    def _info_people(self, root, label):
        people = []
        title_nodes = root.xpath(
            '//span[contains(@class, "module-info-item-title")]'
        )
        for node in title_nodes:
            if _clean("".join(node.itertext())) != label:
                continue
            parent = node.getparent()
            if parent is None:
                continue
            links = parent.xpath(
                './/div[contains(@class, '
                '"module-info-item-content")]//a'
            )
            for link in links:
                name = _clean("".join(link.itertext()))
                if name and name not in people:
                    people.append(name)
        return people

    def _info_text(self, root, label):
        title_nodes = root.xpath(
            '//span[contains(@class, "module-info-item-title")]'
        )
        for node in title_nodes:
            if _clean("".join(node.itertext())) != label:
                continue
            parent = node.getparent()
            if parent is None:
                continue
            content_nodes = parent.xpath(
                './/div[contains(@class, '
                '"module-info-item-content")]'
            )
            if content_nodes:
                return _clean(
                    "".join(content_nodes[0].itertext())
                )
        return ""

    def _detail(self, video_id):
        vod_id = str(video_id or "").strip()
        if not re.match(r"^\d+$", vod_id):
            raise ValueError(
                "detail 缺少有效 vod_id: " + vod_id
            )
        detail_path = "/index.php/vod/detail/id/%s.html" % vod_id
        try:
            html_text = self._fetch_html(detail_path)
        except RuntimeError as error:
            if getattr(error, "status", 0) == 404:
                raise RuntimeError(
                    "视频不存在（站方返回 404）: " + vod_id
                )
            raise
        root = etree.HTML(html_text)
        if root is None:
            raise RuntimeError(
                "站方详情数据异常（页面为空）: " + vod_id
            )
        title = ""
        title_nodes = root.xpath(
            '//div[contains(@class, "module-info-heading")]//h1'
        )
        if title_nodes:
            title = _clean("".join(title_nodes[0].itertext()))
        sources = self._parse_sources(root, vod_id)
        if not title and not sources:
            raise RuntimeError(
                "站方详情数据异常（标题与播放标识皆空）: "
                + vod_id
            )
        if not title:
            raise RuntimeError(
                "站方详情数据异常（标题缺失）: " + vod_id
            )
        poster = ""
        poster_nodes = root.xpath(
            '//div[contains(@class, "module-info-poster")]'
            "//img[@data-original]"
        )
        if poster_nodes:
            poster = _clean(
                poster_nodes[0].get("data-original") or ""
            ).replace("&amp;", "&")
        if not poster.startswith("http"):
            poster = ""
        year = ""
        genres = []
        tag_nodes = root.xpath(
            '//div[contains(@class, "module-info-tag-link")]//a'
        )
        for node in tag_nodes:
            tag = _clean("".join(node.itertext()))
            if not tag:
                continue
            if re.match(r"^\d{4}$", tag) and not year:
                year = tag
            elif tag not in genres:
                genres.append(tag)
        intro = ""
        intro_nodes = root.xpath(
            '//div[contains(@class, '
            '"module-info-introduction-content")]'
        )
        if intro_nodes:
            intro = _clean("".join(intro_nodes[0].itertext()))
        actors = self._info_people(root, "主演：")
        directors = self._info_people(root, "导演：")
        remark = self._info_text(root, "备注：")
        related_items = []
        related_index = html_text.find("相关推荐")
        if related_index != -1:
            related_items, _raw_count = (
                self._parse_poster_cards(
                    html_text[related_index:]
                )
            )
        related_episodes = []
        for item in related_items:
            if len(related_episodes) >= 24:
                break
            if item["vod_id"] == vod_id:
                continue
            related_episodes.append({
                "name": _ep_name(item["vod_name"]),
                "value": item["vod_id"]
            })
        max_episodes = 0
        for source in sources:
            if len(source["episodes"]) > max_episodes:
                max_episodes = len(source["episodes"])
        is_single = max_episodes <= 1
        if related_episodes and sources:
            if is_single:
                sources[0]["episodes"][0]["name"] = _ep_name(
                    title
                )
                for episode in related_episodes:
                    sources[0]["episodes"].append(episode)
            else:
                sources.append({
                    "name": "相关推荐",
                    "episodes": related_episodes
                })
        elif related_episodes and not sources:
            sources.append({
                "name": "相关推荐",
                "episodes": related_episodes
            })
        if not sources:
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
        structured = [title]
        structured.extend(genres)
        if remark:
            structured.append(remark)
        vod = {
            "vod_id": vod_id,
            "vod_name": title,
            "vod_pic": poster,
            "vod_bg": poster,
            "vod_background": poster,
            "vod_banner": poster,
            "vod_remarks": _remarks(remark),
            "vod_actor": " ".join(actors),
            "vod_director": " ".join(directors),
            "vod_content": self._build_summary(
                intro,
                structured
            ),
            "vod_play_from": "$$$".join(play_from),
            "vod_play_url": "$$$".join(play_url)
        }
        if genres:
            vod["type_name"] = genres[-1]
        if year:
            vod["vod_year"] = year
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

    def _player_data(self, html_text):
        match = re.search(
            r"player_aaaa=(\{.*?\})</script>",
            html_text,
            re.S
        )
        if not match:
            return None
        try:
            return json.loads(match.group(1))
        except Exception:
            return None

    def _play_page(self, vod_id, sid, nid):
        play_path = (
            "/index.php/vod/play/id/%s/sid/%s/nid/%s.html"
            % (vod_id, sid, nid)
        )
        try:
            html_text = self._fetch_html(play_path)
        except RuntimeError as error:
            if getattr(error, "status", 0) == 404:
                raise RuntimeError(
                    "视频不存在（站方返回 404）: " + vod_id
                )
            raise
        player = self._player_data(html_text)
        if not player or not player.get("url"):
            raise RuntimeError(
                "站方播放数据异常（播放地址缺失）: " + vod_id
            )
        play_url = str(player.get("url") or "")
        encrypt = player.get("encrypt")
        if encrypt == 2:
            try:
                decoded = base64.b64decode(play_url)
                play_url = unquote(decoded.decode("utf-8"))
            except Exception:
                raise RuntimeError(
                    "站方播放地址解析失败: " + vod_id
                )
        elif encrypt == 1:
            play_url = unquote(play_url)
        play_headers = {
            "User-Agent": UA,
            "Referer": self.siteUrl + "/",
            "Origin": self.siteUrl
        }
        from_code = str(player.get("from") or "")
        player_base = CODE_PLAYER_BASE.get(from_code)
        if player_base:
            return {
                "parse": 1,
                "url": player_base + quote(play_url, safe=""),
                "header": play_headers
            }
        if play_url.startswith("http"):
            path_part = play_url.split("?")[0].lower()
            has_media_suffix = path_part.endswith(
                (".m3u8", ".mp4", ".mkv", ".flv", ".ts", ".mpd")
            )
            if has_media_suffix:
                return {
                    "parse": 0,
                    "url": play_url,
                    "header": play_headers
                }
            if from_code in DIRECT_PLAYER_FROM:
                separator = "&" if "?" in play_url else "?"
                return {
                    "parse": 0,
                    "url": (
                        play_url
                        + separator
                        + "format=.m3u8"
                    ),
                    "header": play_headers
                }
            raise RuntimeError(
                "站方播放地址非直链（%s）: %s"
                % (from_code or "未知线路", vod_id)
            )
        raise RuntimeError(
            "站方线路暂不支持播放（%s）: %s"
            % (from_code or "未知线路", vod_id)
        )

    def playerContent(self, flag, id, vipFlags):
        if not isinstance(vipFlags, list):
            vipFlags = []
        value = str(id or "").strip()
        if value.startswith("notice_"):
            return {
                "parse": 0,
                "url": "",
                "msg": "站方暂无播放线路，请稍后再试"
            }
        match = re.match(r"^(\d+)_(\d+)_(\d+)$", value)
        if match:
            return self._play_page(
                match.group(1),
                match.group(2),
                match.group(3)
            )
        if re.match(r"^\d+$", value):
            detail = self._detail(value)
            vod = detail["list"][0]
            first_line = vod["vod_play_url"].split("$$$")[0]
            first_episode = first_line.split("#")[0]
            first_value = first_episode.split("$", 1)[-1]
            first_match = re.match(
                r"^(\d+)_(\d+)_(\d+)$",
                first_value
            )
            if not first_match:
                raise RuntimeError(
                    "站方详情数据异常（无播放线路）: " + value
                )
            return self._play_page(
                first_match.group(1),
                first_match.group(2),
                first_match.group(3)
            )
        raise ValueError(
            "playerContent 缺少有效播放值: " + value
        )

    def action(self, action):
        return {"msg": "ok"}

    def liveContent(self, url=""):
        return ""

    def proxy(self, params):
        return [404, "text/plain; charset=utf-8", "Proxy not configured"]
