# 花街影院 FongMi 爬虫 v1.2.2（nl373，2026-12-27）
import re
import json
import base64
import urllib.parse
import gzip
import zlib
import html as html_mod

TIMEOUT_MS = 8000

try:
    from base.spider import Spider as BaseSpider
except ImportError:
    class BaseSpider(object):
        pass

_BRAND = "蝴蝶影视"
_LINE_MAIN = "蝴蝶专线"
_BK_PARSE = "https://chisha.ouuoou.cn/play1a5w1/index.php?url="
_BK_API = "https://chisha.ouuoou.cn/play1a5w1/api.php?mpd="
_PLAY_RELAY = "https://huajie-relay.yishengheqiu7679.workers.dev/m3u8?u="
_IMG_KEY = b"OzoTeoS7D>6Y^@z39JmD"
_ENC_DOMAINS = (
    "cdn.bcebos.com",
    "photo.zastatic.com",
    "chisha.pplom.cn",
    "file.zhuyitai.com",
    "oss.zhuyitai.com",
    "ucloudqn.unipus.cn"
)

_AES_SBOX = (
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5,
    0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0,
    0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc,
    0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a,
    0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0,
    0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b,
    0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85,
    0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5,
    0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17,
    0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88,
    0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c,
    0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9,
    0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6,
    0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e,
    0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94,
    0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68,
    0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16
)
_AES_INV_SBOX = [0] * 256
for _i, _v in enumerate(_AES_SBOX):
    _AES_INV_SBOX[_v] = _i
_AES_INV_BYTES = bytes(_AES_INV_SBOX)
_AES_PERM = (0, 13, 10, 7, 4, 1, 14, 11, 8, 5, 2, 15, 12, 9, 6, 3)


def _aes_gmul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        a = (((a << 1) ^ 27) & 255) if (a & 128) else ((a << 1) & 255)
        b >>= 1
    return p


_AES_MUL = {}
for _k in (9, 11, 13, 14):
    _AES_MUL[_k] = [_aes_gmul(_x, _k) for _x in range(256)]
_AES_COL = []
for _coeffs in ((14, 9, 13, 11), (11, 14, 9, 13), (13, 11, 14, 9), (9, 13, 11, 14)):
    _tab = []
    for _x in range(256):
        _tab.append(
            (_AES_MUL[_coeffs[0]][_x] << 24)
            | (_AES_MUL[_coeffs[1]][_x] << 16)
            | (_AES_MUL[_coeffs[2]][_x] << 8)
            | _AES_MUL[_coeffs[3]][_x]
        )
    _AES_COL.append(_tab)


def _aes256_expand(key):
    words = []
    for i in range(8):
        words.append([key[4 * i], key[4 * i + 1], key[4 * i + 2], key[4 * i + 3]])
    rcon = [1, 2, 4, 8, 16, 32, 64]
    for i in range(8, 60):
        t = list(words[i - 1])
        r = i % 8
        if r == 0:
            t = [_AES_SBOX[t[1]] ^ rcon[i // 8 - 1], _AES_SBOX[t[2]], _AES_SBOX[t[3]], _AES_SBOX[t[0]]]
        elif r == 4:
            t = [_AES_SBOX[b] for b in t]
        p = words[i - 8]
        words.append([p[0] ^ t[0], p[1] ^ t[1], p[2] ^ t[2], p[3] ^ t[3]])
    round_keys = []
    for n in range(15):
        raw = b""
        for c in range(4):
            raw += bytes(words[n * 4 + c])
        round_keys.append(int.from_bytes(raw, "big"))
    return round_keys


def _aes256_cbc_decrypt(raw, key):
    if len(key) != 32:
        raise RuntimeError("页面解密密钥长度异常")
    if len(raw) < 32 or (len(raw) - 16) % 16 != 0:
        raise RuntimeError("页面加密数据长度异常")
    iv = raw[:16]
    ct = raw[16:]
    rk = _aes256_expand(key)
    t0, t1, t2, t3 = _AES_COL
    out = bytearray()
    prev = int.from_bytes(iv, "big")
    for off in range(0, len(ct), 16):
        blk = ct[off:off + 16]
        state = int.from_bytes(blk, "big") ^ rk[14]
        for rnd in range(13, 0, -1):
            sb = state.to_bytes(16, "big")
            sb = bytes(sb[i] for i in _AES_PERM).translate(_AES_INV_BYTES)
            state = int.from_bytes(sb, "big") ^ rk[rnd]
            sb = state.to_bytes(16, "big")
            state = (
                ((t0[sb[0]] ^ t1[sb[1]] ^ t2[sb[2]] ^ t3[sb[3]]) << 96)
                | ((t0[sb[4]] ^ t1[sb[5]] ^ t2[sb[6]] ^ t3[sb[7]]) << 64)
                | ((t0[sb[8]] ^ t1[sb[9]] ^ t2[sb[10]] ^ t3[sb[11]]) << 32)
                | (t0[sb[12]] ^ t1[sb[13]] ^ t2[sb[14]] ^ t3[sb[15]])
            )
        sb = state.to_bytes(16, "big")
        sb = bytes(sb[i] for i in _AES_PERM).translate(_AES_INV_BYTES)
        state = (int.from_bytes(sb, "big") ^ rk[0]) ^ prev
        out += state.to_bytes(16, "big")
        prev = int.from_bytes(blk, "big")
    pad = out[-1]
    if pad < 1 or pad > 16 or bytes(out[-pad:]) != bytes([pad]) * pad:
        raise RuntimeError("页面解密校验失败")
    del out[-pad:]
    return bytes(out)


def format_remarks(brand="蝴蝶影视", meta=""):
    clean_meta = str(meta or "").strip()
    clean_meta = re.sub(r"[\r\n\t]+", " ", clean_meta).strip()
    if clean_meta:
        return "%s | %s" % (brand, clean_meta)
    return brand



def _relay_play_url(u):
    s = str(u or "")
    if s.startswith("https://chisha.pplom.cn/") or s.startswith("https://chisha.ouuoou.cn/"):
        return _PLAY_RELAY + urllib.parse.quote(s, safe="")
    return s

class Spider(BaseSpider):
    def __init__(self):
        super(Spider, self).__init__()
        self.version = "1.2.2"
        self.siteUrl = "https://jx2huajy55.a6.yachts"
        self.siteName = "花街影院"
        self.tgGroup = "https://t.me/tvshare23"
        self.brandActor = "🦋 TG群: @tvshare23"
        self.brandDirector = "🦋 蝴蝶影视"
        self._ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
        self.options = {}
        self.extend = ""
        self.cats = [
            ("30", "黑料吃瓜"),
            ("31", "厂牌原创"),
            ("32", "国产精选"),
            ("33", "明星换脸"),
            ("34", "av解说"),
            ("35", "3D动漫"),
            ("64", "父女"),
            ("65", "母子"),
            ("66", "兄妹"),
            ("67", "学生"),
            ("68", "儿媳"),
            ("69", "嫂子"),
            ("70", "小姨"),
            ("71", "全家"),
            ("46", "现代"),
            ("47", "都市"),
            ("48", "大男主"),
            ("49", "大女主"),
            ("50", "超能力"),
            ("91", "脑洞"),
            ("92", "古风"),
            ("93", "AI魔改"),
            ("74", "缅北禁区"),
            ("75", "暗网"),
            ("76", "战争灵异"),
            ("77", "恶心恐怖"),
            ("78", "人兽乱交"),
            ("79", "猎奇百科"),
            ("81", "n号房"),
            ("83", "国产大片"),
            ("84", "日韩精品"),
            ("85", "欧美劲爆"),
            ("86", "直播裸聊"),
            ("87", "反差母狗"),
            ("89", "三级伦理"),
            ("90", "探花约炮"),
            ("55", "短视频"),
            ("56", "ts人妖"),
            ("57", "制服系列"),
            ("58", "SM调教"),
            ("59", "野战车震"),
            ("60", "撸管必看"),
            ("61", "国产主播"),
            ("62", "同性恋")
        ]

    def init(self, extend=""):
        self.extend = extend or ""
        options = {}
        if isinstance(extend, dict):
            options = extend
        elif extend:
            try:
                options = json.loads(extend)
            except Exception:
                options = {}
        host = ""
        if isinstance(options, dict):
            host_raw = options.get("host") or options.get("web_url") or ""
            host = str(host_raw).strip()
        if not host and isinstance(extend, str):
            raw = extend.strip()
            if raw.startswith("http://") or raw.startswith("https://"):
                host = raw
        if host:
            host = host.rstrip("/")
            if host.startswith("http://") or host.startswith("https://"):
                self.siteUrl = host
        self.options = options
        return None

    def isVideoFormat(self, url):
        u = (url or "").lower()
        return ".m3u8" in u or ".mp4" in u

    def manualVideoCheck(self):
        return False

    def destroy(self):
        self.options = {}
        return None

    def _to_int(self, v, default=1):
        try:
            return int(v)
        except Exception:
            return default

    def _fetch(self, target_url, referer="", extra_headers=None):
        if target_url.startswith("//"):
            target_url = "https:" + target_url
        elif target_url.startswith("/"):
            target_url = self.siteUrl + target_url
        headers = {
            "User-Agent": self._ua,
            "Referer": referer if referer else (self.siteUrl + "/"),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
        }
        if extra_headers:
            headers.update(extra_headers)
        last_err = ""
        for attempt in range(2):
            try:
                resp = self.net.req(target_url, {
                    "headers": headers,
                    "timeout": TIMEOUT_MS,
                    "buffer": 3
                })
            except Exception as e:
                last_err = str(e)
                if attempt == 0:
                    continue
                return {"code": -1, "text": "", "bytes": b"", "err": last_err}
            if resp.get("error"):
                last_err = str(resp.get("error"))
                if attempt == 0:
                    continue
                return {"code": -1, "text": "", "bytes": b"", "err": last_err}
            code = resp.get("code", 0)
            raw = resp.get("content", b"")
            if isinstance(raw, str):
                raw = raw.encode("utf-8")
            if not 200 <= code < 300:
                if code in (451, 403, 429) and attempt == 0 and not extra_headers:
                    continue
                try:
                    text = raw.decode("utf-8")
                except Exception:
                    text = raw.decode("latin1", errors="ignore")
                return {"code": code, "text": text, "bytes": raw, "err": "HTTP %s" % code}
            headers_out = resp.get("headers") or {}
            enc = ""
            if isinstance(headers_out, dict):
                enc = headers_out.get("Content-Encoding", "") or ""
                if isinstance(enc, list):
                    enc = enc[0] if enc else ""
            if raw.startswith(b"\x1f\x8b") or enc == "gzip":
                try:
                    raw = gzip.decompress(raw)
                except Exception:
                    pass
            elif enc == "deflate":
                try:
                    raw = zlib.decompress(raw)
                except Exception:
                    try:
                        raw = zlib.decompress(raw, -zlib.MAX_WBITS)
                    except Exception:
                        pass
            try:
                text = raw.decode("utf-8")
            except Exception:
                text = raw.decode("latin1", errors="ignore")
            return {"code": code, "text": text, "bytes": raw, "err": ""}
        return {"code": -1, "text": "", "bytes": b"", "err": last_err}

    def _decode_page(self, html_data):
        if not html_data:
            raise RuntimeError("站点返回空页面")
        m = re.search(r'run\("([A-Za-z0-9+/=]+)",\[([0-9,]+)\]\)', html_data)
        if m:
            raw = base64.b64decode(m.group(1))
            key = bytes(int(x) for x in m.group(2).split(",") if x != "")
            plain = _aes256_cbc_decrypt(raw, key)
            return plain.decode("utf-8")
        m = re.search(r"var str = '([^']+)'", html_data)
        if m:
            d1 = base64.b64decode(m.group(1)).decode("utf-8", errors="ignore")
            d2 = base64.b64decode(d1.strip()).decode("utf-8", errors="ignore")
            if len(d2) > 1000:
                return d2
            raise RuntimeError("页面解码失败")
        return html_data

    def _fetch_html(self, url, must_contain=None, referer=None):
        res = self._fetch(url, referer=referer or "")
        if res.get("code", 0) != 200:
            raise RuntimeError("请求失败 %s %s" % (res.get("err", ""), url))
        html_data = self._decode_page(res.get("text", ""))
        if must_contain and must_contain not in html_data:
            raise RuntimeError("页面内容异常 %s" % url)
        return html_data

    @staticmethod
    def _clean(text):
        if not text:
            return ""
        text = html_mod.unescape(text)
        return re.sub(r"<[^>]+>", "", text).strip()

    def _abs_url(self, url):
        if not url:
            return ""
        url = url.strip()
        if url.startswith("http"):
            return url
        if url.startswith("//"):
            return "https:" + url
        return urllib.parse.urljoin(self.siteUrl, url)

    def _is_enc_pic(self, url):
        u = (url or "").lower()
        if u.endswith(".gif"):
            return False
        return any(d in u for d in _ENC_DOMAINS) or u.endswith(".txt")

    def _proxy_pic(self, url):
        url = self._abs_url(url)
        if not url:
            return ""
        if not self._is_enc_pic(url):
            return url
        try:
            return self.proxyUrl({"type": "img", "url": url})
        except Exception:
            return "%s@Referer=%s" % (url, self.siteUrl + "/")

    def _extract_cover(self, inner):
        if not inner:
            return ""
        inner = re.sub(r"<!--.*?-->", "", inner, flags=re.S)
        cands = []
        for im in re.finditer(r"<img[^>]+>", inner, re.I):
            tag = im.group(0)
            for attr in ("data-original", "data-src", "data-lazy-src", "data-echo", "srcset", "src"):
                am = re.search(r'%s\s*=\s*["\']([^"\']+)["\']' % attr, tag, re.I)
                if not am:
                    continue
                cand = am.group(1).strip().split()[0]
                if not cand or cand.startswith("data:"):
                    continue
                low = cand.lower()
                if any(k in low for k in ("loading.gif", "placeholder", "blank.", "pixel.", "spinner", "faiusr.com")):
                    continue
                cands.append(cand)
        for cand in cands:
            if self._is_enc_pic(cand):
                return self._proxy_pic(cand)
        for cand in cands:
            low = cand.lower()
            if low.endswith(".gif"):
                continue
            if any(ext in low for ext in (".jpg", ".jpeg", ".png", ".webp", ".txt")):
                return self._proxy_pic(cand)
        return self._proxy_pic(cands[0]) if cands else ""

    def _parse_vod_list(self, html_data):
        cards = []
        seen = set()
        if not html_data:
            return cards
        for m in re.finditer(r'<li[^>]*class="[^"]*dj-card[^"]*"[^>]*>(.*?)</li>', html_data, re.S | re.I):
            inner = m.group(1)
            am = re.search(r'href="/index\.php/vod/detail/id/(\d+)\.html"', inner)
            if not am:
                continue
            vid = am.group(1)
            if vid in seen:
                continue
            title = ""
            tm = re.search(r'class="dj-card__title"[^>]*>([^<]+)</p>', inner)
            if tm:
                title = tm.group(1).strip()
            if not title:
                tm = re.search(r'<img[^>]+alt="([^"]+)"', inner)
                if tm:
                    title = tm.group(1).strip()
            title = self._clean(title)
            if not title:
                continue
            if any(w in title for w in (
                    "小朋友", "萝莉", "幼女", "未成年", "儿童",
                    "小学生", "初中生", "幼童", "萝太", "正太"
                )):
                continue
            seen.add(vid)
            meta_parts = []
            em = re.search(r'class="dj-card__ep"[^>]*>([^<]+)</span>', inner)
            if em:
                meta_parts.append(em.group(1).strip())
            sm = re.search(r'class="dj-card__state"[^>]*>([^<]+)</span>', inner)
            if sm:
                meta_parts.append(sm.group(1).strip())
            cards.append({
                "vod_id": vid,
                "vod_name": title,
                "vod_pic": self._extract_cover(inner),
                "vod_remarks": format_remarks("蝴蝶影视", " ".join(meta_parts)),
                "style": {"type": "rect", "ratio": 0.75}
            })
        for m in re.finditer(r'<li[^>]*class="[^"]*content-item[^"]*"[^>]*>(.*?)</li>', html_data, re.S | re.I):
            inner = m.group(1)
            am = re.search(r'href="/index\.php/vod/detail/id/(\d+)\.html"', inner)
            if not am:
                continue
            vid = am.group(1)
            if vid in seen:
                continue
            title = ""
            pm = re.search(r'<div[^>]*class="[^"]*content-text[^"]*"[^>]*>\s*<p>([^<]{2,160})</p>', inner, re.S | re.I)
            if pm:
                title = pm.group(1).strip()
            if not title:
                tm = re.search(r'<img[^>]+alt="([^"]{2,160})"', inner)
                if tm:
                    title = tm.group(1).strip()
            if not title:
                tm = re.search(r'title="([^"]{2,160})"', inner)
                if tm:
                    title = tm.group(1).strip()
            title = self._clean(title)
            if not title:
                continue
            if any(w in title for w in (
                    "小朋友", "萝莉", "幼女", "未成年", "儿童",
                    "小学生", "初中生", "幼童", "萝太", "正太"
                )):
                continue
            seen.add(vid)
            rm_match = re.search(r'<span[^>]+class=[\'"][^\'"]*remarks[^\'"]*[\'"][^>]*>([^<]+)</span>', inner, re.I)
            raw_rm = rm_match.group(1).strip() if rm_match else ""
            cards.append({
                "vod_id": vid,
                "vod_name": title,
                "vod_pic": self._extract_cover(inner),
                "vod_remarks": format_remarks("蝴蝶影视", raw_rm),
                "style": {"type": "rect", "ratio": 1.78}
            })
        return cards

    def _page_result(self, html_data, cards, pg, limit=20):
        pg = self._to_int(pg, 1)
        if pg < 1:
            pg = 1
        total = None
        pagecount = None
        m = re.search(r"共(\d+)条数据,当前(\d+)/(\d+)页", html_data or "")
        if m:
            total = int(m.group(1))
            pagecount = int(m.group(3))
        if pagecount is not None and pagecount >= 1 and pg > pagecount:
            return {"list": [], "page": pg, "pagecount": pagecount, "limit": limit, "total": total or 0}
        if not cards and (total is None or total == 0):
            return {"list": [], "page": pg, "pagecount": 1, "limit": limit, "total": 0}
        if total is None:
            total = len(cards)
        if pagecount is None or pagecount < 1:
            pagecount = pg + 1 if cards else 1
        return {"list": cards, "page": pg, "pagecount": pagecount, "limit": limit, "total": total}

    def _brand_content(self, title, type_name, vid, rec_names):
        lines = [
            "🦋 蝴蝶影视交流群: @tvshare23",
            "当前主站: " + self.siteUrl,
            "━" * 28
        ]
        lines.append("片名：" + title)
        if type_name:
            lines.append("分类：" + type_name)
        lines.append("片源：" + _BRAND)
        lines.append("编号：" + str(vid))
        if rec_names:
            lines.append("相关推荐：" + "、".join(rec_names[:6]))
        return "\n".join(lines)

    @staticmethod
    def _is_sample(url):
        low = (url or "").lower()
        return any(k in low for k in ("sample", "preview", "trailer", "advert"))

    def _resolve_bkplayer(self, code):
        code = (code or "").strip()
        if not re.match(r"^[0-9a-f]{32}$", code):
            return ""
        res = self._fetch(_BK_PARSE + code, referer=self.siteUrl + "/")
        if res.get("code", 0) != 200:
            return ""
        mm = re.search(r"api\.php\?mpd=([0-9a-f]{32})", res.get("text", ""))
        if not mm:
            return ""
        return _BK_API + mm.group(1)

    def _play_config(self, vid, sid, nid):
        play_url = "%s/index.php/vod/play/id/%s/sid/%s/nid/%s.html" % (self.siteUrl, vid, sid, nid)
        ph = self._fetch_html(play_url, must_contain="data-sg-packed", referer=self.siteUrl + "/")
        m = re.search(r"data-sg-packed>\(0,eval\)\(decodeURIComponent\(escape\(atob\('([A-Za-z0-9+/=]+)'\)\)\)\)", ph)
        if not m:
            raise RuntimeError("播放页配置缺失")
        packed = base64.b64decode(m.group(1)).decode("utf-8")
        cm = re.search(r'var C = (\{.*?\});', packed)
        if not cm:
            raise RuntimeError("播放页配置解析失败")
        cfg = json.loads(cm.group(1))
        token = str(cfg.get("token", "") or "")
        api = str(cfg.get("api", "") or "")
        if not token or not api:
            raise RuntimeError("播放页配置不完整")
        res = self._fetch(self._abs_url(api), referer=play_url, extra_headers={
            "Accept": "application/json",
            "X-Requested-With": "XMLHttpRequest",
            "X-Mac-Player-Token": token
        })
        if res.get("code", 0) != 200:
            raise RuntimeError("播放配置请求失败 %s" % res.get("err", ""))
        data = json.loads(res.get("text", ""))
        if not isinstance(data, dict) or data.get("code") != 0:
            msg = ""
            if isinstance(data, dict):
                msg = str(data.get("msg", "") or "")
            raise RuntimeError(msg or "播放配置获取失败")
        ptype = str(data.get("type", "") or "")
        if ptype == "empty":
            raise RuntimeError("暂无播放地址")
        candidates = []
        if data.get("url"):
            candidates.append(str(data.get("url")))
        src = str(data.get("src", "") or "")
        if src:
            parsed = urllib.parse.urlparse(src)
            qs = urllib.parse.parse_qs(parsed.query)
            if qs.get("url"):
                candidates.append(qs["url"][0])
            candidates.append(src)
        for cand in candidates:
            cand = cand.replace("\\/", "/").strip()
            mm = re.search(r"https?://[^\s\"'<>]+\.m3u8[^\s\"'<>]*", cand, re.I)
            if mm and not self._is_sample(mm.group(0)):
                return mm.group(0)
            if self.isVideoFormat(cand) and not self._is_sample(cand):
                return cand
        raise RuntimeError("播放地址未返回")

    def _mime_of(self, data):
        if data[:3] == b"\xff\xd8\xff":
            return "image/jpeg"
        if data[:4] == b"\x89PNG":
            return "image/png"
        if data[:4] == b"GIF8":
            return "image/gif"
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return "image/webp"
        return ""

    def _detail_cover(self, dh, title):
        m = re.search(r'<img[^>]+class="[^"]*mac-vod-cover[^"]*"[^>]*>', dh, re.I)
        if m:
            pic = self._extract_cover(m.group(0))
            if pic:
                return pic
        if title:
            for im in re.finditer(r"<img[^>]+>", dh, re.I):
                tag = im.group(0)
                am = re.search(r'alt="([^"]+)"', tag)
                if am and self._clean(am.group(1)) == title:
                    pic = self._extract_cover(tag)
                    if pic:
                        return pic
        return ""

    def _detail(self, video_id):
        vid = str(video_id or "").strip()
        if not re.match(r"^\d+$", vid):
            return {"list": [], "msg": "缺少影片 ID"}
        durl = "%s/index.php/vod/detail/id/%s.html" % (self.siteUrl, vid)
        try:
            dh = self._fetch_html(durl, must_contain="vod/play", referer=self.siteUrl + "/")
        except Exception as e:
            return {"list": [], "msg": str(e)}
        title = ""
        hm = re.search(r"<h1[^>]*>([^<]+)</h1>", dh, re.I)
        if hm:
            title = self._clean(hm.group(1))
        if not title:
            tm = re.search(r"<title>([^<]+)</title>", dh, re.I)
            if tm:
                title = self._clean(tm.group(1))
                title = re.split(r"详情介绍", title)[0].strip()
        if not title:
            return {"list": [], "msg": "详情解析失败"}
        type_name = ""
        bm = re.search(r'cat_pos_l">(.*?)</span>', dh, re.S)
        if bm:
            links = re.findall(r'/index\.php/vod/type/id/\d+\.html"[^>]*>([^<]+)</a>', bm.group(1))
            if links:
                type_name = self._clean(links[-1])
        if not type_name:
            am = re.search(r"<b>分类</b>\s*([^<]+)</span>", dh)
            if am:
                type_name = self._clean(am.group(1))
        pic = self._detail_cover(dh, title)
        eps = []
        seen_eps = set()
        for em in re.finditer(
            r'data-nid="(\d+)" href="/index\.php/vod/play/id/%s/sid/(\d+)/nid/(\d+)\.html" title="([^"]+)"' % vid,
            dh
        ):
            sid = em.group(2)
            nid = em.group(3)
            key = (sid, nid)
            if key in seen_eps:
                continue
            seen_eps.add(key)
            ep_title = self._clean(em.group(4))
            name_match = re.search(r"(第\d+集)$", ep_title)
            ep_name = name_match.group(1) if name_match else ("第%s集" % nid)
            eps.append("%s$%s|%s|%s" % (ep_name, vid, sid, nid))
        if not eps:
            for em in re.finditer(r'href="/index\.php/vod/play/id/%s/sid/(\d+)/nid/(\d+)\.html"' % vid, dh):
                sid = em.group(1)
                nid = em.group(2)
                key = (sid, nid)
                if key in seen_eps:
                    continue
                seen_eps.add(key)
                ep_name = "正片" if nid == "1" else ("第%s集" % nid)
                eps.append("%s$%s|%s|%s" % (ep_name, vid, sid, nid))
        if not eps:
            return {"list": [], "msg": "详情页无播放集数"}
        recs = []
        rec_names = []
        guess = re.search(r'<section class="mac-guess".*?</section>', dh, re.S)
        if guess:
            for gm in re.finditer(
                r'<li class="mac-guess-item">\s*<a href="/index\.php/vod/detail/id/(\d+)\.html" title="([^"]+)"',
                guess.group(0),
                re.S
            ):
                rec_id = gm.group(1)
                rec_title = self._clean(gm.group(2))
                if rec_id == vid or not rec_title:
                    continue
                if any(w in rec_title for w in (
                    "小朋友", "萝莉", "幼女", "未成年", "儿童",
                    "小学生", "初中生", "幼童", "萝太", "正太"
                )):
                    continue
                if rec_id in [r[0] for r in recs]:
                    continue
                recs.append((rec_id, rec_title))
                rec_names.append(rec_title)
                if len(recs) >= 6:
                    break
        play_from = _LINE_MAIN
        play_url = "#".join(eps)
        if recs:
            rec_eps = []
            for rec_id, rec_title in recs:
                safe_name = rec_title.replace("$", "").replace("#", "")[:40]
                rec_eps.append("%s$%s" % (safe_name, rec_id))
            play_from = _LINE_MAIN + "$$$相关推荐"
            play_url = play_url + "$$$" + "#".join(rec_eps)
        vod = {
            "vod_id": vid,
            "vod_name": title,
            "vod_pic": pic,
            "vod_bg": pic,
            "vod_background": pic,
            "vod_banner": pic,
            "vod_remarks": "蝴蝶影视",
            "type_name": type_name,
            "vod_actor": self.brandActor,
            "vod_director": self.brandDirector,
            "vod_content": self._brand_content(title, type_name, vid, rec_names),
            "vod_play_from": play_from,
            "vod_play_url": play_url
        }
        return {"list": [vod]}

    def detailContent(self, ids):
        if not ids:
            return {"list": []}
        responses = [self._detail(video_id) for video_id in ids]
        for response in responses:
            if not response.get("list"):
                return {"list": [], "msg": response.get("msg", "详情解析失败")}
        return {**responses[0], "list": [item for response in responses for item in response["list"]]}

    def playerContent(self, flag, id, vipFlags):
        if not isinstance(vipFlags, list):
            vipFlags = []
        raw_id = str(id or "").strip()
        headers = {
            "User-Agent": self._ua,
            "Origin": self.siteUrl
        }
        try:
            if raw_id.startswith(_BK_PARSE) or re.match(r"^[0-9a-f]{32}$", raw_id):
                code = raw_id[len(_BK_PARSE):].strip().split("&")[0] if raw_id.startswith(_BK_PARSE) else raw_id
                api_url = self._resolve_bkplayer(code)
                if not api_url:
                    return {"parse": 0, "msg": "播放地址未返回"}
                joiner = "&" if "?" in api_url else "?"
                return {"parse": 0, "url": _relay_play_url(api_url) + "&format=.m3u8", "header": headers}
            if raw_id.startswith("http") and self.isVideoFormat(raw_id):
                return {"parse": 0, "url": _relay_play_url(raw_id), "header": headers}
            vid = ""
            sid = "1"
            nid = "1"
            pm = re.match(r"^(\d+)\|(\d+)\|(\d+)$", raw_id)
            if pm:
                vid, sid, nid = pm.group(1), pm.group(2), pm.group(3)
            elif re.match(r"^\d+$", raw_id):
                vid = raw_id
            elif raw_id.startswith("http"):
                um = re.search(r"/vod/play/id/(\d+)/sid/(\d+)/nid/(\d+)", raw_id)
                if um:
                    vid, sid, nid = um.group(1), um.group(2), um.group(3)
            if not vid:
                return {"parse": 0, "msg": "无效的播放 ID"}
            play_url = self._play_config(vid, sid, nid)
            if ".m3u8" not in play_url.lower() and ".mp4" not in play_url.lower():
                joiner = "&" if "?" in play_url else "?"
                play_url = play_url + joiner + "format=.m3u8"
            return {"parse": 0, "url": _relay_play_url(play_url), "header": headers}
        except Exception as e:
            return {"parse": 0, "msg": str(e)}

    def homeContent(self, filter):
        classes = []
        for tid, name in self.cats:
            classes.append({"type_id": tid, "type_name": name})
        result = {"class": classes}
        if filter:
            result["filters"] = {}
        return result

    def homeVideoContent(self):
        html_data = self._fetch_html(self.siteUrl + "/", must_contain="vod/detail")
        cards = self._parse_vod_list(html_data)
        if not cards:
            raise RuntimeError("首页未解析到卡片")
        return {"list": cards}

    def categoryContent(self, tid, pg, filter, extend):
        pg = self._to_int(pg, 1)
        if pg < 1:
            pg = 1
        if pg <= 1:
            url = "%s/index.php/vod/type/id/%s.html" % (self.siteUrl, tid)
        else:
            url = "%s/index.php/vod/type/id/%s/page/%d.html" % (self.siteUrl, tid, pg)
        html_data = self._fetch_html(url, must_contain="vod/detail")
        cards = self._parse_vod_list(html_data)
        return self._page_result(html_data, cards, pg)

    def searchContent(self, key, quick, pg="1"):
        pg = self._to_int(pg, 1)
        if pg < 1:
            pg = 1
        kw = urllib.parse.quote(str(key or "").strip())
        if pg <= 1:
            url = "%s/index.php/vod/search.html?wd=%s" % (self.siteUrl, kw)
        else:
            url = "%s/index.php/vod/search/page/%d/wd/%s.html" % (self.siteUrl, pg, kw)
        html_data = self._fetch_html(url)
        cards = self._parse_vod_list(html_data)
        return self._page_result(html_data, cards, pg)

    def action(self, action):
        return {"msg": "不支持此操作"}

    def liveContent(self, url=""):
        return {"list": []}

    def proxy(self, params):
        if not isinstance(params, dict):
            params = {}
        url = str(params.get("url", "") or "").strip()
        if not url.startswith("http"):
            return [400, "text/plain", b"bad url"]
        host = urllib.parse.urlparse(url).hostname or ""
        if host in ("localhost", "127.0.0.1", "::1"):
            return [400, "text/plain", b"bad url"]
        try:
            resp = self.net.req(url, {
                "headers": {
                    "User-Agent": self._ua,
                    "Referer": self.siteUrl + "/",
                    "Accept": "*/*"
                },
                "timeout": TIMEOUT_MS,
                "buffer": 3
            })
        except Exception:
            return [502, "text/plain", b"proxy fetch failed"]
        if resp.get("error"):
            return [502, "text/plain", b"proxy fetch failed"]
        code = resp.get("code", 0)
        if not 200 <= code < 300:
            return [502, "text/plain", b"proxy upstream error"]
        raw = resp.get("content", b"")
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        if len(raw) > 20 * 1024 * 1024:
            return [502, "text/plain", b"body over 20MiB"]
        mime = self._mime_of(raw)
        if mime:
            return [200, mime, raw]
        text = raw.decode("utf-8", errors="ignore").strip()
        if not text:
            return [502, "text/plain", b"empty"]
        text = re.sub(r"\s+", "", text)
        try:
            binary = base64.b64decode(text)
        except Exception:
            return [404, "text/plain", b"bad image data"]
        out = bytes(b ^ _IMG_KEY[i % len(_IMG_KEY)] for i, b in enumerate(binary))
        mime = self._mime_of(out)
        if not mime:
            return [404, "text/plain", b"bad image magic"]
        return [200, mime, out]
