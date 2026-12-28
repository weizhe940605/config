# TheXXX FongMi 爬虫 v1.0.0（Kavi，2026-12-25）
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


DEFAULT_HOST = "https://xxxsp.sbs"
DEFAULT_UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
PAGE_SIZE = 24
CATEGORIES = [
    ("latest", "最新发布", "filter", "latest", ""),
    ("most-viewed", "观看最多", "filter", "most-viewed", ""),
    ("popular", "热门推荐", "filter", "popular", ""),
    ("random", "随机推荐", "filter", "random", ""),
    ("cat-7", "精品中字", "cat", "7", "%e7%b2%be%e5%93%81%e4%b8%ad%e5%ad%97"),
    ("cat-37052", "嫩妹", "cat", "37052", "%e5%ab%a9%e5%a6%b9"),
    ("cat-82978", "黑料吃瓜", "cat", "82978", "%e9%bb%91%e6%96%99%e5%90%83%e7%93%9c"),
    ("cat-6", "主播", "cat", "6", "%e4%b8%bb%e6%92%ad"),
    ("cat-90728", "國產自拍", "cat", "90728", "%e5%9c%8b%e7%94%a2%e8%87%aa%e6%8b%8d"),
    ("cat-9760", "日韓視頻", "cat", "9760", "%e6%97%a5%e9%9f%93%e8%a6%96%e9%a0%bb"),
    ("cat-9", "福利姬", "cat", "9", "%e7%a6%8f%e5%88%a9%e5%a7%ac"),
    ("cat-91162", "歐美中字", "cat", "91162", "%e6%ad%90%e7%be%8e%e4%b8%ad%e5%ad%97"),
    ("cat-3", "反差母狗", "cat", "3", "%e5%8f%8d%e5%b7%ae%e6%af%8d%e7%8b%97"),
    ("cat-8", "無碼", "cat", "8", "%e7%84%a1%e7%a2%bc"),
    ("cat-97112", "歐美精品", "cat", "97112", "%e6%ad%90%e7%be%8e%e7%b2%be%e5%93%81"),
    ("tags", "热门标签", "tags", "", ""),
    ("cat-10", "戶外車震", "cat", "10", "%e6%88%b6%e5%a4%96%e8%bb%8a%e9%9c%87"),
    ("cat-4", "探花約炮", "cat", "4", "%e6%8e%a2%e8%8a%b1%e7%b4%84%e7%82%ae"),
    ("cat-97113", "綠奴淫妻", "cat", "97113", "%e7%b6%a0%e5%a5%b4%e6%b7%ab%e5%a6%bb"),
    ("cat-5", "背德亂倫", "cat", "5", "%e8%83%8c%e5%be%b7%e4%ba%82%e5%80%ab"),
    ("cat-82979", "自拍", "cat", "82979", "%e8%87%aa%e6%8b%8d"),
    ("cat-9759", "重口SM", "cat", "9759", "%e9%87%8d%e5%8f%a3sm"),
    ("cat-1", "未分类", "cat", "1", "uncategorized"),
]
TAG_OPTIONS = [
    ("37355", "中出"),
    ("8503", "玩法"),
    ("122873", "交合"),
    ("124202", "瞬间插入"),
    ("39226", "调教"),
    ("115930", "单体作品"),
    ("37082", "巨乳"),
    ("40069", "痴女"),
    ("37447", "深喉"),
    ("40324", "口交"),
    ("39696", "人妻"),
    ("37444", "内射"),
    ("115680", "美腿"),
    ("37126", "诱惑"),
    ("124191", "美尻"),
    ("38197", "爆乳"),
    ("37626", "口爆"),
    ("1833", "身材"),
    ("37084", "少女"),
    ("115942", "已婚妇女"),
    ("1512", "潮吹"),
    ("38115", "剧情"),
    ("38280", "露出"),
    ("124206", "綑绑"),
    ("98317", "软体"),
    ("115943", "白天出轨"),
    ("39412", "偷情"),
    ("37121", "黑丝"),
    ("37236", "白虎"),
    ("39161", "出轨"),
    ("39672", "接吻"),
    ("114709", "顏射"),
    ("39448", "苗条"),
    ("86811", "多P"),
    ("93778", "脚交"),
    ("40458", "乳交"),
    ("116166", "淫乱真实"),
    ("44140", "荡妇"),
    ("40238", "痉挛"),
    ("115931", "戏剧"),
    ("99404", "长身"),
    ("115934", "无码破解"),
    ("124190", "泡姬"),
    ("37677", "主播"),
    ("1621", "娇小"),
    ("3062", "女上位"),
    ("91166", "熟女"),
    ("40407", "骑乘"),
    ("118523", "痴汉"),
    ("124201", "●伦"),
]
SORT_OPTIONS = [
    ("", "默认排序"),
    ("date-desc", "最新优先"),
    ("date-asc", "最早优先"),
    ("title-asc", "标题排序"),
]


class _NotFound(Exception):
    pass


def _text(value):
    if value is None:
        return ""
    text = str(value)
    return text.strip()


def _clean_text(value):
    text = _text(value)
    text = re.sub(r"<[^>]*>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _remarks(meta):
    clean = _clean_text(meta)
    if clean:
        return "蝴蝶影视 | " + clean
    return "蝴蝶影视"


class Spider(BaseSpider):
    def __init__(self):
        try:
            super(Spider, self).__init__()
        except Exception:
            pass
        self.siteUrl = DEFAULT_HOST
        self.siteName = "TheXXX"
        self._ua = DEFAULT_UA
        self.options = {}

    def init(self, extend=""):
        self.siteUrl = DEFAULT_HOST
        self._ua = DEFAULT_UA
        self.options = {}
        host = ""
        if isinstance(extend, dict):
            self.options = extend
            host = _text(extend.get("host"))
        elif extend:
            raw = _text(extend)
            if raw.startswith("http"):
                host = raw
            else:
                try:
                    parsed = json.loads(raw)
                except Exception:
                    parsed = None
                if isinstance(parsed, dict):
                    self.options = parsed
                    host = _text(parsed.get("host"))
        if host.startswith("http"):
            cleaned = host.rstrip("/")
            self.siteUrl = cleaned
        return None

    def destroy(self):
        self.options = {}
        return None

    def _host(self):
        host = _text(getattr(self, "siteUrl", ""))
        if host.startswith("http"):
            return host.rstrip("/")
        return DEFAULT_HOST

    def _agent(self):
        agent = _text(getattr(self, "_ua", ""))
        if agent:
            return agent
        return DEFAULT_UA

    def _headers(self, referer=""):
        headers = {}
        headers["User-Agent"] = self._agent()
        if referer:
            headers["Referer"] = referer
        else:
            headers["Referer"] = self._host() + "/"
        headers["Accept-Language"] = "zh-CN,zh;q=0.9"
        return headers

    def _abs_url(self, url):
        value = _text(url)
        value = html.unescape(value)
        if not value:
            return ""
        if value.startswith("//"):
            return "https:" + value
        if value.startswith("http"):
            return value
        if value.startswith("/"):
            return self._host() + value
        return self._host() + "/" + value

    def _rewrite_host(self, url):
        value = _text(url)
        if not value:
            return ""
        parsed = urllib.parse.urlparse(value)
        if not parsed.netloc:
            return self._abs_url(value)
        host = urllib.parse.urlparse(self._host())
        rebuilt = urllib.parse.urlunparse(
            (
                host.scheme,
                host.netloc,
                parsed.path,
                parsed.params,
                parsed.query,
                "",
            )
        )
        return rebuilt

    def _req(self, url, timeout_ms, buffer_mode=0):
        options = {}
        options["headers"] = self._headers()
        options["timeout"] = timeout_ms
        if buffer_mode:
            options["buffer"] = buffer_mode
        response = self.net.req(url, options)
        if not isinstance(response, dict):
            raise RuntimeError("请求失败：响应形状异常")
        error = response.get("error")
        if error:
            raise RuntimeError("请求失败：" + _text(error))
        code = response.get("code")
        try:
            code = int(code)
        except Exception:
            code = 0
        content = response.get("content")
        headers = response.get("headers")
        if not isinstance(headers, dict):
            headers = {}
        return code, content, headers

    def _req_text(self, url, timeout_ms):
        code, content, headers = self._req(url, timeout_ms)
        if isinstance(content, bytes):
            text = content.decode("utf-8", "replace")
        elif content is None:
            text = ""
        else:
            text = str(content)
        return code, text, headers

    def _header_int(self, headers, name):
        wanted = name.lower()
        for key in headers:
            key_text = _text(key)
            if key_text.lower() == wanted:
                value = headers.get(key)
                if isinstance(value, list):
                    value = value[0] if value else ""
                try:
                    return int(_text(value))
                except Exception:
                    return -1
        return -1

    def _style(self):
        style = {}
        style["type"] = "rect"
        style["ratio"] = 1.78
        return style

    def _poster_pic(self, poster):
        value = _text(poster)
        if not value:
            return ""
        try:
            params = {}
            params["type"] = "img"
            params["url"] = value
            proxied = self.proxyUrl(params)
        except Exception:
            return value
        proxied_text = _text(proxied)
        if proxied_text:
            return proxied_text
        return value

    def _sort_filter(self):
        values = []
        for value, name in SORT_OPTIONS:
            option = {}
            option["n"] = name
            option["v"] = value
            values.append(option)
        group = {}
        group["key"] = "sort"
        group["name"] = "排序"
        group["init"] = ""
        group["value"] = values
        return group

    def _tag_filter(self):
        values = []
        first = {}
        first["n"] = "全部标签"
        first["v"] = ""
        values.append(first)
        for value, name in TAG_OPTIONS:
            option = {}
            option["n"] = name
            option["v"] = value
            values.append(option)
        group = {}
        group["key"] = "tag"
        group["name"] = "标签"
        group["init"] = ""
        group["value"] = values
        return group

    def homeContent(self, filter):
        classes = []
        filters = {}
        for type_id, type_name, kind, value, slug in CATEGORIES:
            entry = {}
            entry["type_id"] = type_id
            entry["type_name"] = type_name
            classes.append(entry)
            if filter:
                if kind == "tags":
                    filters[type_id] = [self._tag_filter()]
                elif kind == "cat" or type_id == "latest":
                    filters[type_id] = [self._sort_filter()]
        result = {}
        result["class"] = classes
        if filter:
            result["filters"] = filters
        return result

    def _entry(self, tid):
        wanted = _text(tid)
        for type_id, type_name, kind, value, slug in CATEGORIES:
            if type_id == wanted:
                entry = {}
                entry["type_id"] = type_id
                entry["type_name"] = type_name
                entry["kind"] = kind
                entry["value"] = value
                entry["slug"] = slug
                return entry
        match = re.match(r"^cat-(\d+)$", wanted)
        if match:
            entry = {}
            entry["type_id"] = wanted
            entry["type_name"] = wanted
            entry["kind"] = "cat"
            entry["value"] = match.group(1)
            entry["slug"] = ""
            return entry
        entry = {}
        entry["type_id"] = wanted
        entry["type_name"] = wanted
        entry["kind"] = "filter"
        entry["value"] = wanted
        entry["slug"] = ""
        return entry

    def _page_num(self, pg):
        try:
            page = int(pg)
        except Exception:
            page = 1
        if page < 1:
            page = 1
        return page

    def _page_shape(self, items, page, pagecount, limit, total, msg=""):
        result = {}
        result["list"] = items
        result["page"] = int(page)
        result["pagecount"] = int(pagecount)
        if result["pagecount"] < 1:
            result["pagecount"] = 1
        result["limit"] = int(limit)
        if result["limit"] < 1:
            result["limit"] = PAGE_SIZE
        result["total"] = int(total)
        if result["total"] < 0:
            result["total"] = len(items)
        if msg:
            result["msg"] = msg
        return result

    def _parse_cards(self, html_text):
        items = []
        seen = {}
        pattern = re.compile(
            r"<article\b([^>]*)>(.*?)</article>",
            re.S,
        )
        for match in pattern.finditer(html_text):
            attrs = match.group(1)
            block = match.group(2)
            id_match = re.search(r'data-post-id="(\d+)"', attrs)
            if not id_match:
                id_match = re.search(r'data-post-id="(\d+)"', block)
            if not id_match:
                continue
            post_id = id_match.group(1)
            if post_id in seen:
                continue
            link_match = re.search(
                r'<a[^>]*href="([^"]+)"[^>]*title="([^"]*)"',
                block,
            )
            page_url = ""
            title = ""
            if link_match:
                page_url = link_match.group(1)
                title = link_match.group(2)
            else:
                link_match = re.search(
                    r'<a[^>]*title="([^"]*)"[^>]*href="([^"]+)"',
                    block,
                )
                if link_match:
                    title = link_match.group(1)
                    page_url = link_match.group(2)
            if not title:
                title_match = re.search(
                    r'class="entry-header"[^>]*>(.*?)</header>',
                    block,
                    re.S,
                )
                if title_match:
                    title = title_match.group(1)
            title = _clean_text(title)
            if not title:
                continue
            poster = ""
            poster_match = re.search(r'data-main-thumb="([^"]+)"', attrs)
            if not poster_match:
                poster_match = re.search(r'data-main-thumb="([^"]+)"', block)
            if not poster_match:
                poster_match = re.search(r'<img[^>]*src="([^"]+)"', block)
            if poster_match:
                poster = self._abs_url(poster_match.group(1))
            meta = ""
            views_match = re.search(
                r'class="views"[^>]*>(.*?)</span>',
                block,
                re.S,
            )
            if views_match:
                views = _clean_text(views_match.group(1))
                if views:
                    meta = views + " 次观看"
            rating_match = re.search(
                r'rating-bar-meter"[^>]*style="width:\s*(\d+)%"',
                block,
            )
            if rating_match:
                rating = "好评 " + rating_match.group(1) + "%"
                if meta:
                    meta = meta + " · " + rating
                else:
                    meta = rating
            seen[post_id] = True
            card = {}
            card["id"] = post_id
            card["title"] = title
            card["poster"] = poster
            card["meta"] = meta
            card["url"] = self._abs_url(page_url)
            items.append(card)
        return items

    def _card_from_html(self, card):
        vod = {}
        vod["vod_id"] = card.get("id")
        vod["vod_name"] = card.get("title")
        vod["vod_pic"] = self._poster_pic(card.get("poster"))
        vod["vod_remarks"] = _remarks(card.get("meta"))
        vod["style"] = self._style()
        return vod

    def _card_from_post(self, post, enrich):
        post_id = _text(post.get("id"))
        title = ""
        title_obj = post.get("title")
        if isinstance(title_obj, dict):
            title = _clean_text(title_obj.get("rendered"))
        poster = ""
        meta = ""
        extra = enrich.get(post_id)
        if isinstance(extra, dict):
            poster = _text(extra.get("poster"))
            meta = _text(extra.get("meta"))
        if not meta:
            date_text = _text(post.get("date"))
            if len(date_text) >= 10:
                meta = date_text[:10]
        vod = {}
        vod["vod_id"] = post_id
        vod["vod_name"] = title
        vod["vod_pic"] = self._poster_pic(poster)
        vod["vod_remarks"] = _remarks(meta)
        vod["style"] = self._style()
        return vod

    def _rest_posts(self, params):
        query = urllib.parse.urlencode(params)
        url = self._host() + "/wp-json/wp/v2/posts?" + query
        code, text, headers = self._req_text(url, 6000)
        if code == 400 and "rest_post_invalid_page_number" in text:
            return [], 0, 0
        if code < 200 or code >= 300:
            raise RuntimeError("接口请求失败 HTTP " + str(code))
        try:
            data = json.loads(text)
        except Exception:
            raise RuntimeError("接口返回不是有效数据")
        if not isinstance(data, list):
            raise RuntimeError("接口返回形状异常")
        total = self._header_int(headers, "X-WP-Total")
        pagecount = self._header_int(headers, "X-WP-TotalPages")
        if total < 0:
            total = len(data)
        if pagecount < 0:
            pagecount = 1
            if total > PAGE_SIZE:
                pagecount = (total + PAGE_SIZE - 1) // PAGE_SIZE
        return data, total, pagecount

    def _rest_params(self, page):
        params = {}
        params["per_page"] = str(PAGE_SIZE)
        params["page"] = str(page)
        params["_fields"] = "id,title,link,date,categories,tags"
        return params

    def _html_url_for(self, entry, page):
        kind = entry.get("kind")
        slug = _text(entry.get("slug"))
        if kind == "cat" and slug:
            url = self._host() + "/" + slug + "/"
            if page > 1:
                url = url + "page/" + str(page) + "/"
            return url
        if kind == "filter":
            value = _text(entry.get("value"))
            if page > 1:
                url = self._host() + "/page/" + str(page) + "/"
                url = url + "?filter=" + urllib.parse.quote(value)
                return url
            return self._host() + "/?filter=" + urllib.parse.quote(value)
        return ""

    def _fetch_html_cards(self, url, timeout_ms):
        code, text, headers = self._req_text(url, timeout_ms)
        if code == 404:
            return []
        if code < 200 or code >= 300:
            raise RuntimeError("页面请求失败 HTTP " + str(code))
        if "Your request was blocked" in text:
            raise RuntimeError("站方拦截当前网络出口")
        return self._parse_cards(text)

    def _enrich_map(self, url):
        result = {}
        if not url:
            return result
        try:
            cards = self._fetch_html_cards(url, 4000)
        except Exception:
            return result
        for card in cards:
            result[card.get("id")] = card
        return result

    def _rest_list(self, params, page, enrich_url):
        posts, total, pagecount = self._rest_posts(params)
        enrich = {}
        if posts and enrich_url:
            enrich = self._enrich_map(enrich_url)
        items = []
        for post in posts:
            if not isinstance(post, dict):
                continue
            vod = self._card_from_post(post, enrich)
            if vod.get("vod_id") and vod.get("vod_name"):
                items.append(vod)
        if pagecount < 1:
            pagecount = 1
        return self._page_shape(items, page, pagecount, PAGE_SIZE, total)

    def _html_list(self, url, page):
        cards = self._fetch_html_cards(url, 8000)
        items = []
        for card in cards:
            items.append(self._card_from_html(card))
        if not items:
            if page > 1:
                return self._page_shape([], page, page, PAGE_SIZE, 0)
            msg = "列表为空或站方拦截当前网络，请稍后重试或检查主站节点"
            return self._page_shape([], page, 1, PAGE_SIZE, 0, msg)
        limit = len(items)
        if limit < PAGE_SIZE:
            limit = PAGE_SIZE
        return self._page_shape(items, page, page + 1, limit, len(items))

    def homeVideoContent(self):
        entry = self._entry("latest")
        params = self._rest_params(1)
        enrich_url = self._html_url_for(entry, 1)
        try:
            result = self._rest_list(params, 1, enrich_url)
        except Exception as error:
            result = {}
            result["list"] = []
            result["msg"] = _text(error)
            return result
        home = {}
        home["list"] = result.get("list")
        return home

    def categoryContent(self, tid, pg, filter, extend):
        page = self._page_num(pg)
        entry = self._entry(tid)
        kind = entry.get("kind")
        sort = ""
        tag = ""
        if isinstance(extend, dict):
            sort = _text(extend.get("sort"))
            tag = _text(extend.get("tag"))
        html_url = self._html_url_for(entry, page)
        if kind == "tags":
            params = self._rest_params(page)
            if tag:
                params["tags"] = tag
            try:
                return self._rest_list(params, page, "")
            except Exception as error:
                return self._page_shape([], page, 1, PAGE_SIZE, 0, _text(error))
        if sort and (kind == "cat" or entry.get("type_id") == "latest"):
            params = self._rest_params(page)
            if kind == "cat":
                params["categories"] = _text(entry.get("value"))
            if sort == "date-asc":
                params["orderby"] = "date"
                params["order"] = "asc"
            elif sort == "title-asc":
                params["orderby"] = "title"
                params["order"] = "asc"
            else:
                params["orderby"] = "date"
                params["order"] = "desc"
            try:
                return self._rest_list(params, page, "")
            except Exception as error:
                return self._page_shape([], page, 1, PAGE_SIZE, 0, _text(error))
        if kind == "cat" or entry.get("type_id") == "latest":
            params = self._rest_params(page)
            if kind == "cat":
                params["categories"] = _text(entry.get("value"))
            try:
                return self._rest_list(params, page, html_url)
            except Exception as rest_error:
                if not html_url:
                    msg = _text(rest_error)
                    return self._page_shape([], page, 1, PAGE_SIZE, 0, msg)
                try:
                    return self._html_list(html_url, page)
                except Exception as html_error:
                    msg = _text(html_error)
                    return self._page_shape([], page, 1, PAGE_SIZE, 0, msg)
        try:
            return self._html_list(html_url, page)
        except Exception as error:
            if entry.get("type_id") == "random":
                offset = random.randint(0, 200)
                params = self._rest_params(page + offset)
                try:
                    result = self._rest_list(params, page, "")
                    result["pagecount"] = page + 1
                    return result
                except Exception as rest_error:
                    msg = _text(rest_error)
                    return self._page_shape([], page, 1, PAGE_SIZE, 0, msg)
            return self._page_shape([], page, 1, PAGE_SIZE, 0, _text(error))

    def searchContent(self, key, quick, pg="1"):
        page = self._page_num(pg)
        keyword = _text(key)
        if not keyword:
            return self._page_shape([], page, 1, PAGE_SIZE, 0)
        params = self._rest_params(page)
        params["search"] = keyword
        if page > 1:
            html_url = self._host() + "/page/" + str(page) + "/"
            html_url = html_url + "?s=" + urllib.parse.quote(keyword)
        else:
            html_url = self._host() + "/?s=" + urllib.parse.quote(keyword)
        try:
            return self._rest_list(params, page, html_url)
        except Exception as rest_error:
            try:
                return self._html_list(html_url, page)
            except Exception as html_error:
                msg = _text(html_error)
                return self._page_shape([], page, 1, PAGE_SIZE, 0, msg)

    def _term_names(self, post, taxonomy):
        names = []
        embedded = post.get("_embedded")
        if not isinstance(embedded, dict):
            return names
        groups = embedded.get("wp:term")
        if not isinstance(groups, list):
            return names
        for group in groups:
            if not isinstance(group, list):
                continue
            for term in group:
                if not isinstance(term, dict):
                    continue
                if term.get("taxonomy") == taxonomy:
                    name = _clean_text(term.get("name"))
                    if name:
                        names.append(name)
        return names

    def _extract_poster(self, html_text):
        patterns = [
            r'property="og:image"[^>]*content="([^"]+)"',
            r'content="([^"]+)"[^>]*property="og:image"',
            r'name="twitter:image"[^>]*content="([^"]+)"',
            r'<video[^>]*poster="([^"]+)"',
            r'data-main-thumb="([^"]+)"',
        ]
        for pattern in patterns:
            match = re.search(pattern, html_text)
            if match:
                return self._abs_url(match.group(1))
        return ""

    def _episode_name(self, title):
        name = _clean_text(title)
        name = name.replace("$", "")
        name = name.replace("#", "")
        name = name.strip()
        if len(name) > 40:
            name = name[:40]
        if not name:
            name = "播放"
        return name

    def _build_vod(self, post_id, title, poster, genres, tags, actors, date_text, related):
        lines = []
        lines.append("🦋 蝴蝶影视交流群: @tvshare23")
        lines.append("当前主站: " + self._host())
        divider = ""
        for index in range(28):
            divider = divider + "━"
        lines.append(divider)
        lines.append("标题：" + title)
        if genres:
            genre_text = "、".join(genres)
            lines.append("分类：" + genre_text)
        if tags:
            shown = tags[:6]
            tag_text = "、".join(shown)
            lines.append("标签：" + tag_text)
        lines.append("片源：TheXXX")
        lines.append("编号：" + post_id)
        if related:
            names = []
            for card in related[:6]:
                names.append(card.get("title"))
            related_text = "、".join(names)
            lines.append("相关推荐：" + related_text)
        content = "\n".join(lines)
        content = content.replace("导演", "")
        actor_text = "🦋 TG群: @tvshare23"
        if actors:
            actor_names = "、".join(actors)
            actor_text = actor_names + " 🦋 TG群: @tvshare23"
        play_from = "蝴蝶专线"
        play_url = "播放$" + post_id
        if related:
            related_parts = []
            for card in related:
                episode = self._episode_name(card.get("title"))
                episode = episode + "$" + _text(card.get("id"))
                related_parts.append(episode)
            related_url = "#".join(related_parts)
            play_from = play_from + "$$$相关推荐"
            play_url = play_url + "$$$" + related_url
        meta = ""
        if len(date_text) >= 10:
            meta = date_text[:10]
        vod = {}
        vod["vod_id"] = post_id
        vod["vod_name"] = title
        vod["vod_pic"] = self._poster_pic(poster)
        vod["vod_bg"] = _text(poster)
        vod["vod_background"] = _text(poster)
        vod["vod_banner"] = _text(poster)
        vod["vod_actor"] = actor_text
        vod["vod_director"] = "🦋 蝴蝶影视"
        vod["vod_remarks"] = _remarks(meta)
        vod["vod_content"] = content
        vod["vod_play_from"] = play_from
        vod["vod_play_url"] = play_url
        vod["style"] = self._style()
        if genres:
            vod["vod_class"] = "、".join(genres)
        if len(date_text) >= 4:
            year = date_text[:4]
            if year.isdigit():
                vod["vod_year"] = year
        return vod

    def _detail_one(self, video_id):
        post_id = _text(video_id)
        if not post_id:
            raise _NotFound("编号为空")
        post = None
        page_url = ""
        rest_error = ""
        url = self._host() + "/wp-json/wp/v2/posts/"
        url = url + urllib.parse.quote(post_id)
        url = url + "?_embed=1"
        try:
            code, text, headers = self._req_text(url, 5000)
            if code == 404:
                raise _NotFound("未找到该影片")
            if code < 200 or code >= 300:
                raise RuntimeError("接口请求失败 HTTP " + str(code))
            post = json.loads(text)
            if not isinstance(post, dict):
                raise RuntimeError("接口返回形状异常")
        except _NotFound:
            raise
        except Exception as error:
            rest_error = _text(error)
            post = None
        title = ""
        genres = []
        tags = []
        actors = []
        date_text = ""
        if isinstance(post, dict):
            title_obj = post.get("title")
            if isinstance(title_obj, dict):
                title = _clean_text(title_obj.get("rendered"))
            link = _text(post.get("link"))
            if link:
                page_url = self._rewrite_host(link)
            genres = self._term_names(post, "category")
            tags = self._term_names(post, "post_tag")
            actors = self._term_names(post, "actors")
            date_text = _text(post.get("date"))
        if not page_url:
            page_url = self._host() + "/?p=" + urllib.parse.quote(post_id)
        poster = ""
        related = []
        html_error = ""
        try:
            code, html_text, headers = self._req_text(page_url, 5000)
            if code < 200 or code >= 300:
                raise RuntimeError("页面请求失败 HTTP " + str(code))
            if "Your request was blocked" in html_text:
                raise RuntimeError("站方拦截当前网络出口")
            poster = self._extract_poster(html_text)
            if not title:
                title_match = re.search(
                    r"<title>([^<]+)</title>",
                    html_text,
                )
                if title_match:
                    title = _clean_text(title_match.group(1))
                    title = re.sub(r"\s*-\s*TheXXX\s*$", "", title)
            cards = self._parse_cards(html_text)
            for card in cards:
                if card.get("id") == post_id:
                    continue
                related.append(card)
                if len(related) >= 12:
                    break
        except Exception as error:
            html_error = _text(error)
        if not title:
            if isinstance(post, dict):
                if html_error:
                    raise RuntimeError(html_error)
                raise RuntimeError("详情标题为空，请稍后重试")
            if rest_error and html_error:
                raise RuntimeError(html_error)
            raise _NotFound("未找到该影片")
        vod = self._build_vod(
            post_id,
            title,
            poster,
            genres,
            tags,
            actors,
            date_text,
            related,
        )
        return vod

    def detailContent(self, ids):
        if not ids:
            result = {}
            result["list"] = []
            return result
        items = []
        try:
            for video_id in ids:
                vod = self._detail_one(video_id)
                items.append(vod)
        except _NotFound as error:
            result = {}
            result["list"] = []
            if len(ids) > 1:
                result["msg"] = _text(error)
            return result
        except Exception as error:
            result = {}
            result["list"] = []
            result["msg"] = _text(error)
            return result
        result = {}
        result["list"] = items
        return result

    def _extract_media(self, html_text):
        text = html_text.replace("\\/", "/")
        urls = []
        seen = {}
        patterns = [
            r'<source[^>]*src="([^"]+)"',
            r"<source[^>]*src='([^']+)'",
            r'<video[^>]*src="([^"]+)"',
            r"""["'](https?:[^"']+\.(?:m3u8|mp4)(?:\?[^"']*)?)["']""",
            r"""file\s*:\s*["']([^"']+)["']""",
        ]
        for pattern in patterns:
            for match in re.finditer(pattern, text):
                url = self._abs_url(match.group(1))
                lower = url.lower()
                is_media = ".m3u8" in lower or ".mp4" in lower
                if is_media and url not in seen:
                    seen[url] = True
                    urls.append(url)
        return urls

    def _extract_embed(self, html_text):
        for match in re.finditer(r'<iframe[^>]*src="([^"]+)"', html_text):
            url = self._abs_url(match.group(1))
            lower = url.lower()
            blocked = "google" in lower
            blocked = blocked or "facebook" in lower
            blocked = blocked or "twitter" in lower
            blocked = blocked or "recaptcha" in lower
            blocked = blocked or lower.startswith("about:")
            if not blocked and lower.startswith("http"):
                return url
        return ""

    def _media_score(self, url):
        lower = url.lower()
        score = 0
        if ".mp4" in lower and ".m3u8" not in lower:
            score = score + 1
        if "preview" in lower:
            score = score + 2
        if "sample" in lower:
            score = score + 2
        if "trailer" in lower:
            score = score + 2
        return score

    def _play_headers(self, page_url):
        headers = {}
        headers["Referer"] = page_url
        headers["User-Agent"] = self._agent()
        parsed = urllib.parse.urlparse(page_url)
        if parsed.scheme and parsed.netloc:
            headers["Origin"] = parsed.scheme + "://" + parsed.netloc
        return headers

    def _direct_result(self, url, page_url):
        play_url = url
        parsed = urllib.parse.urlparse(play_url)
        path = parsed.path.lower()
        if ".m3u8" not in path and ".mp4" not in path:
            lower = play_url.lower()
            suffix = "format=.m3u8"
            if ".mp4" in lower and ".m3u8" not in lower:
                suffix = "format=.mp4"
            if "?" in play_url:
                play_url = play_url + "&" + suffix
            else:
                play_url = play_url + "?" + suffix
        result = {}
        result["parse"] = 0
        result["url"] = play_url
        result["header"] = self._play_headers(page_url)
        return result

    def playerContent(self, flag, id, vipFlags):
        if not isinstance(vipFlags, list):
            vipFlags = []
        target = _text(id)
        if not target:
            result = {}
            result["parse"] = 0
            result["url"] = ""
            result["header"] = self._play_headers(self._host() + "/")
            result["msg"] = "播放编号为空，请返回详情页重新点播"
            return result
        lower = target.lower()
        if target.startswith("http") and (".m3u8" in lower or ".mp4" in lower):
            return self._direct_result(target, self._host() + "/")
        page_url = ""
        if target.startswith("http"):
            page_url = target
        else:
            url = self._host() + "/wp-json/wp/v2/posts/"
            url = url + urllib.parse.quote(target)
            url = url + "?_fields=link"
            try:
                code, text, headers = self._req_text(url, 4000)
                if code >= 200 and code < 300:
                    data = json.loads(text)
                    if isinstance(data, dict):
                        link = _text(data.get("link"))
                        if link:
                            page_url = self._rewrite_host(link)
            except Exception:
                page_url = ""
            if not page_url:
                page_url = self._host() + "/?p=" + urllib.parse.quote(target)
        try:
            code, html_text, headers = self._req_text(page_url, 6000)
            if code < 200 or code >= 300:
                raise RuntimeError("页面请求失败 HTTP " + str(code))
            if "Your request was blocked" in html_text:
                raise RuntimeError("站方拦截当前网络出口")
        except Exception as error:
            result = {}
            result["parse"] = 0
            result["url"] = ""
            result["header"] = self._play_headers(page_url)
            result["msg"] = _text(error) + "，请稍后重试或检查主站节点"
            return result
        media = self._extract_media(html_text)
        if media:
            best = media[0]
            best_score = self._media_score(best)
            for url in media[1:]:
                score = self._media_score(url)
                if score < best_score:
                    best = url
                    best_score = score
            return self._direct_result(best, page_url)
        embed = self._extract_embed(html_text)
        if embed:
            result = {}
            result["parse"] = 1
            result["url"] = embed
            result["header"] = self._play_headers(page_url)
            return result
        result = {}
        result["parse"] = 0
        result["url"] = ""
        result["header"] = self._play_headers(page_url)
        result["msg"] = "未解析到播放直链，请稍后重试或检查主站节点"
        return result

    def manualVideoCheck(self):
        return True

    def isVideoFormat(self, url):
        value = _text(url)
        if not value:
            return False
        lower = value.lower()
        if "preview.mp4" in lower:
            return False
        if "sample.mp4" in lower:
            return False
        if "trailer.mp4" in lower:
            return False
        if "native-ad" in lower:
            return False
        if "stat.php" in lower:
            return False
        if ".m3u8" in lower:
            return True
        if ".mp4" in lower:
            return True
        if ".flv" in lower:
            return True
        if ".ts" in lower:
            return True
        return False

    def proxy(self, params):
        if not isinstance(params, dict):
            return [400, "text/plain", b"bad params"]
        url = _text(params.get("url"))
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return [400, "text/plain", b"bad url"]
        host = _text(parsed.hostname)
        if not host:
            return [400, "text/plain", b"bad url"]
        if "@" in parsed.netloc:
            return [400, "text/plain", b"bad url"]
        lower_host = host.lower()
        if lower_host == "localhost":
            return [400, "text/plain", b"bad url"]
        if re.match(r"^\d+\.\d+\.\d+\.\d+$", host):
            return [400, "text/plain", b"bad url"]
        try:
            code, content, headers = self._req(url, 8000, 3)
        except Exception:
            return [502, "text/plain", b"fetch failed"]
        if code < 200 or code >= 300:
            return [502, "text/plain", b"fetch failed"]
        if isinstance(content, str):
            body = content.encode("utf-8")
        elif isinstance(content, (bytes, bytearray)):
            body = bytes(content)
        else:
            return [502, "text/plain", b"bad body"]
        if not body:
            return [502, "text/plain", b"empty body"]
        if len(body) > 20 * 1024 * 1024:
            return [502, "text/plain", b"body too large"]
        mime = ""
        if body[:3] == b"\xff\xd8\xff":
            mime = "image/jpeg"
        elif body[:8] == b"\x89PNG\r\n\x1a\n":
            mime = "image/png"
        elif body[:6] in (b"GIF87a", b"GIF89a"):
            mime = "image/gif"
        elif body[:4] == b"RIFF" and body[8:12] == b"WEBP":
            mime = "image/webp"
        if not mime:
            return [502, "text/plain", b"not an image"]
        return [200, mime, body]
