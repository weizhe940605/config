# UAA有爱爱 FongMi 爬虫 v1.0.0（Kavi，2026-12-25）
import html
import json
import math
import re
import urllib.parse

TIMEOUT_MS = 8000
PAGE_SIZE = 48
DEFAULT_HOST = "https://www.vip260801.com"
DEFAULT_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"

CATEGORIES = [
    {
        "type_id": "all",
        "type_name": "全部视频",
        "value": "",
    },
    {
        "type_id": "rihan",
        "type_name": "日韩片",
        "value": "日韩片",
    },
    {
        "type_id": "guochan",
        "type_name": "国产片",
        "value": "国产片",
    },
    {
        "type_id": "oumei",
        "type_name": "欧美片",
        "value": "欧美片",
    },
    {
        "type_id": "ai",
        "type_name": "AI生成",
        "value": "AI生成",
    },
    {
        "type_id": "hdongman",
        "type_name": "H动漫",
        "value": "H动漫",
    },
    {
        "type_id": "rank",
        "type_name": "视频排行榜",
        "value": "",
    },
    {
        "type_id": "actress",
        "type_name": "女优排行榜",
        "value": "",
    },
    {
        "type_id": "authors",
        "type_name": "片商排行榜",
        "value": "",
    },
    {
        "type_id": "tags",
        "type_name": "标签说明",
        "value": "",
    },
]

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass

TAG_GROUPS = [
    {
        "name": "作品题材",
        "tags": [
            "穿越",
            "重生",
            "都市",
            "架空历史",
            "科幻",
            "乱伦",
            "奇幻",
            "同人",
            "武侠",
            "系统",
            "乡村",
            "校园",
            "玄幻",
            "异能",
            "娱乐明星",
        ],
    },
    {
        "name": "视频特色",
        "tags": [
            "2小时以上",
            "4K高清",
            "4小时以上",
            "8小时以上",
            "AI生成作品",
            "AI重制版",
            "ASMR颅内高潮",
            "JOI",
            "PMV",
            "暗黑系",
            "不露脸",
            "残忍画面",
            "出道作",
            "纯欲系",
            "大男主",
            "大女主",
            "单体作品",
            "典藏神作",
            "店长珍藏",
            "恶搞",
            "二次元",
            "犯罪",
            "复活作",
            "感谢祭",
            "共演作品",
            "官能",
            "国产",
            "合集",
            "纪录片",
            "纪念作",
            "节日限定",
            "解禁作",
            "惊悚片",
            "局部特写",
            "剧情",
            "里番",
            "联动作品",
            "灵异",
            "美少女电影",
            "民国",
            "魔鬼系",
            "魔镜号",
            "母女花",
            "男友视角",
            "脑洞",
            "逆袭",
            "虐恋",
            "破处",
            "权谋",
            "热点改编",
            "三级片",
            "实写化",
            "适合女生",
            "双胞胎",
            "素人作品",
            "台日合作",
            "特别企划",
            "特效",
            "甜宠",
            "妄想奇特",
            "唯美写真",
            "无做爱场面",
            "形象俱乐部",
            "性爱教学",
            "悬疑",
            "移籍作",
            "引退",
            "游戏",
            "原作改编",
            "昭和系",
            "真人秀",
            "真实拍摄",
            "中日合作",
            "中文字幕",
            "主播福利",
            "综艺",
        ],
    },
    {
        "name": "剧情玩法",
        "tags": [
            "2泊3日",
            "3P",
            "4P",
            "69式",
            "BDSM",
            "Cosplay",
            "M男",
            "M女",
            "NTR",
            "PARTY",
            "SM",
            "阿黑颜",
            "按摩",
            "绑架",
            "背德",
            "鞭打",
            "边打电话边做爱",
            "不伦",
            "插入异物",
            "潮吹",
            "车震",
            "惩罚",
            "成人玩具",
            "出差",
            "出轨",
            "触手",
            "春药",
            "纯爱",
            "催眠",
            "寸止",
            "搭讪",
            "打屁股",
            "打手枪",
            "大潮喷",
            "滴蜡",
            "电车",
            "电竞",
            "调教",
            "毒龙",
            "赌博",
            "多P群交",
            "二郎腿交",
            "反差",
            "放尿",
            "粪便",
            "奉仕",
            "复仇",
            "肛交",
            "搞笑",
            "格斗",
            "隔丝插入",
            "勾引",
            "灌肠",
            "鬼畜",
            "合宿",
            "黑帮",
            "后宫",
            "后入",
            "护理",
            "换妻",
            "回乡",
            "绘画",
            "火车便当",
            "即尺",
            "集体颜射",
            "加班",
            "监禁",
            "捡尸",
            "健身",
            "交换伴侣",
            "接待",
            "街访",
            "街头福利",
            "接吻",
            "姐妹花",
            "金主包养",
            "精神控制",
            "精油",
            "竞技",
            "拘束",
            "绝顶高潮",
            "看病",
            "看房",
            "拷问",
            "嗑嗨",
            "口爆",
            "口交",
            "口球",
            "捆绑",
            "老少欢",
            "立场逆转",
            "恋爱",
            "恋物癖",
            "两男两女",
            "两男一女",
            "猎艳",
            "凌辱",
            "流汗",
            "露出",
            "旅行",
            "乱交",
            "轮奸",
            "麻将",
            "买春",
            "媚药",
            "猛烈性交",
            "迷奸",
            "眠奸",
            "面试",
            "目前犯",
            "男女互换",
            "内射中出",
            "逆推",
            "女上位",
            "女体盛",
            "女性SPA",
            "女优访谈",
            "女优面试",
            "泡泡浴",
            "喷奶",
            "骑乘",
            "潜入",
            "欠债肉偿",
            "强奸",
            "寝取",
            "拳交",
            "全裸勤务",
            "群交",
            "人兽",
            "肉便器",
            "乳交",
            "辱骂",
            "乳液",
            "入室侵犯",
            "润滑油",
            "瘙痒",
            "色诱",
            "上门福利",
            "上门辅导",
            "上门家访",
            "上门推销",
            "摄影",
            "摄影会",
            "深喉",
            "身体涂鸦",
            "湿身",
            "时间静止",
            "手交",
            "手指插入",
            "双飞",
            "双龙入洞",
            "双穴同插",
            "睡奸",
            "瞬间插入",
            "四爱",
            "素股",
            "素股插入",
            "剃毛",
            "舔蛋蛋",
            "舔脚",
            "舔舐",
            "舔穴",
            "挑战",
            "跳蛋",
            "跳舞",
            "偷窥",
            "偷拍",
            "吞精",
            "脱粪",
            "外送茶",
            "往身上撒尿",
            "猥亵",
            "尾行",
            "洗澡",
            "仙人跳",
            "相部屋",
            "相亲",
            "胁迫",
            "谢罪",
            "新闻播报",
            "刑具",
            "性骚扰",
            "羞耻",
            "学园祭",
            "颜面骑乘",
            "颜射",
            "艳遇",
            "遥控",
            "野战",
            "一泊两日",
            "一男多女",
            "一日恋人",
            "淫乱",
            "淫语",
            "隐奸",
            "饮尿",
            "诱骗女性",
            "瑜珈",
            "欲求不满",
            "援交",
            "约会",
            "约炮",
            "运动",
            "早漏",
            "粘滑・湿滑",
            "枕营业",
            "直播",
            "职场",
            "指交",
            "制服诱惑",
            "重口",
            "主奴调教",
            "住院",
            "自拍",
            "自慰",
            "走光",
            "足交",
            "醉酒",
        ],
    },
    {
        "name": "角色体征",
        "tags": [
            "白虎",
            "产奶",
            "超爆乳",
            "丑男",
            "穿孔",
            "大屌",
            "大黑屌",
            "大屁股/巨尻",
            "大乳头",
            "大乳晕",
            "大长腿",
            "短发",
            "粉木耳",
            "粉嫩乳头",
            "丰满肉体",
            "肤白",
            "肤黑",
            "刚毛",
            "高颜值",
            "骨感",
            "红发",
            "混血",
            "肌肉女",
            "假乳",
            "假小子",
            "金发",
            "九头身",
            "巨屌",
            "巨乳",
            "马尾",
            "馒头屄",
            "猫女",
            "美脚",
            "美乳",
            "美腿",
            "美臀",
            "美穴",
            "魅魔纹",
            "苗条",
            "明星脸",
            "浓密阴毛",
            "胖妹",
            "贫乳",
            "清纯",
            "乳钉",
            "乳环",
            "软体",
            "双马尾",
            "童颜",
            "童颜巨乳",
            "纹身",
            "稀疏阴毛",
            "小只马",
            "性感",
            "眼镜娘",
            "孕肚",
            "长身",
        ],
    },
    {
        "name": "角色年龄",
        "tags": [
            "大叔",
            "大爷",
            "酷儿",
            "老翁",
            "老妪",
            "年上",
            "年下",
            "少妇",
            "少年",
            "御姐",
        ],
    },
    {
        "name": "角色气质",
        "tags": [
            "J系",
            "S女",
            "傲娇",
            "拜金女",
            "坂道系",
            "碧池",
            "变态",
            "病娇",
            "草食系",
            "超辣",
            "超骚",
            "痴汉",
            "痴女",
            "处男",
            "处女",
            "大姐姐",
            "大小姐",
            "单纯娘",
            "单亲母亲",
            "荡妇",
            "地雷系",
            "地味",
            "港区女子",
            "贵妇",
            "豪放女",
            "极品美人",
            "可爱",
            "辣妹-GAL系",
            "绿茶婊",
            "萝莉",
            "蛮横娇羞",
            "美人",
            "美人妻",
            "美少女",
            "萌宅",
            "名媛",
            "内向",
            "女神",
            "女王",
            "绮丽御姐",
            "轻熟女",
            "人妻",
            "人气女优",
            "肉食系",
            "若妻",
            "三十路",
            "丧女",
            "少女",
            "神待娘",
            "熟女",
            "顺从",
            "四十路",
            "素人",
            "体育系",
            "田舍娘",
            "团地妻",
            "未亡人",
            "温柔",
            "文艺女",
            "五十路",
            "小动物系",
            "小恶魔",
            "羞涩",
            "野性",
            "阴角系",
            "元气系",
            "孕妇",
            "宅男",
            "宅女",
            "正太",
            "正统派",
            "知性",
            "治愈系",
            "中性",
        ],
    },
    {
        "name": "角色癖好",
        "tags": [
            "萝莉控",
            "女王控",
            "丝袜控",
            "臀控",
            "性虐癖",
            "胸控/恋乳癖",
            "颜控",
            "御姐控",
            "正太控",
            "制服控",
            "足控/恋足癖",
        ],
    },
    {
        "name": "角色性向",
        "tags": [
            "Futa",
            "Gay/男同",
            "TS",
            "女同/百合",
            "人妖",
            "帅T",
            "双性",
            "同性",
            "伪娘",
            "秀吉",
            "药娘",
        ],
    },
    {
        "name": "角色关系",
        "tags": [
            "阿姨",
            "表姐",
            "表妹",
            "伯母",
            "大姨子",
            "弟媳",
            "夫妻",
            "父女",
            "父亲",
            "干妈",
            "干女儿",
            "公媳",
            "姑姑",
            "骨科",
            "闺蜜",
            "继父",
            "继姐",
            "继妹",
            "继母",
            "继女",
            "姐弟",
            "姐夫",
            "姐妹",
            "舅妈",
            "客户",
            "老板的女人",
            "老板娘",
            "邻居",
            "母女",
            "母亲的朋友",
            "母子",
            "女房东",
            "女友闺蜜",
            "女友姐姐",
            "女友妹妹",
            "女租客",
            "炮友",
            "朋友的妈妈",
            "朋友女友",
            "朋友妻",
            "妻子",
            "前女友",
            "前任",
            "青梅竹马",
            "情侣",
            "情人",
            "嫂子",
            "上司",
            "上司女友",
            "婶婶",
            "师生",
            "师徒",
            "室友",
            "叔嫂",
            "叔叔",
            "孙女",
            "同事",
            "同事女友",
            "同学",
            "外甥女",
            "未婚妻",
            "下属",
            "下属女友",
            "小三",
            "小姨",
            "小姨子",
            "兄妹",
            "学姐",
            "学妹",
            "学长",
            "养女",
            "爷爷",
            "姨妈",
            "岳母",
            "侄女",
            "侄子",
            "主仆",
        ],
    },
    {
        "name": "视频场景",
        "tags": [
            "AV拍摄现场",
            "DVD店",
            "KTV夜总会",
            "按摩店",
            "巴士",
            "办公室",
            "保健室",
            "便利商店",
            "餐厅",
            "仓库",
            "超市",
            "出租屋",
            "厨房",
            "地铁",
            "电梯",
            "电影院",
            "赌场",
            "发廊",
            "饭店",
            "飞机",
            "废墟",
            "风俗店",
            "更衣室",
            "工厂",
            "公共场所",
            "宫廷",
            "公园",
            "海滩",
            "豪门",
            "画室",
            "荒岛",
            "会所",
            "火车",
            "计程车",
            "监狱",
            "健身房",
            "建筑工地",
            "教室",
            "酒吧夜店",
            "酒店",
            "居酒屋",
            "咖啡店",
            "客厅",
            "垃圾屋",
            "楼道",
            "露营",
            "美容院",
            "民宿",
            "末世",
            "泡泡浴店",
            "汽车",
            "商店",
            "宿舍",
            "体育馆",
            "田舍",
            "停车场",
            "图书馆",
            "网吧",
            "卫生间",
            "温泉",
            "卧室",
            "学校",
            "阳台",
            "野外",
            "医院",
            "疫情",
            "异世界",
            "泳池",
            "娱乐圈",
            "浴场",
            "浴室",
            "帐篷",
            "诊所",
            "自宅",
        ],
    },
    {
        "name": "角色身份",
        "tags": [
            "AI女优",
            "AI女友",
            "Coser",
            "DJ",
            "OL",
            "按摩小姐",
            "霸总",
            "白人男优",
            "白人女优",
            "保姆",
            "不良少女",
            "店员",
            "房屋仲介",
            "风俗娘",
            "福利姬",
            "高中生",
            "格斗家",
            "公主",
            "国产女优",
            "韩国女优",
            "荷官",
            "黑人",
            "护士",
            "技师",
            "记者",
            "家庭主妇",
            "检察官",
            "教练",
            "教师",
            "精神小妹",
            "柜台小姐",
            "看板娘",
            "空姐",
            "拉拉队",
            "辣妹",
            "啦啦队员",
            "灵媒师",
            "妈妈",
            "美少女战士",
            "秘书",
            "魔法少女",
            "模特",
            "魔物娘",
            "女工",
            "女公关",
            "女仆",
            "女业务",
            "女优",
            "女贼",
            "女战士",
            "女主持",
            "偶像",
            "泡姫",
            "清扫员",
            "忍者",
            "赛车女郎",
            "丧尸",
            "杀手",
            "社工",
            "社团助理",
            "实习生",
            "兽娘",
            "私人教练",
            "搜查官",
            "台湾女优",
            "泰国女优",
            "外国人",
            "外送妹",
            "外围",
            "网红",
            "巫女",
            "舞蹈老师",
            "舞娘",
            "香港女优",
            "校花",
            "新娘",
            "性爱娃娃",
            "修女",
            "学生",
            "妖怪",
            "妖精",
            "医生",
            "艺人",
            "异种族",
            "游泳教练",
            "运动员",
            "政客",
            "主播",
            "赘婿",
            "罪犯",
        ],
    },
    {
        "name": "情趣玩具",
        "tags": [
            "按摩棒",
            "鼻钩",
            "飞机杯",
            "肛塞",
            "假阳具",
            "捆绳",
            "扩肛器",
            "扩阴器",
            "炮机",
            "佩戴式假阳具",
            "皮鞭",
            "乳头夹",
            "双头龙",
            "尾巴",
            "项圈",
            "羽毛",
            "贞操带",
        ],
    },
    {
        "name": "角色服饰",
        "tags": [
            "COSPLAY服饰",
            "JK校服",
            "OL套装",
            "白丝",
            "白袜",
            "包臀裙",
            "比基尼",
            "吊带袜",
            "丁字裤",
            "高跟鞋",
            "公关礼服",
            "古装",
            "过膝袜",
            "和服",
            "黑丝",
            "护士制服",
            "婚纱",
            "紧身裤",
            "紧身裙",
            "紧身衣",
            "警察制服",
            "军人制服",
            "空姐制服",
            "口罩",
            "蕾丝",
            "连裤袜",
            "裸体围裙",
            "洛丽塔",
            "猫耳装饰",
            "蒙面",
            "迷你裙",
            "内衣",
            "牛仔裤",
            "女扮男装",
            "女仆制服",
            "泡泡袜",
            "皮裤",
            "皮物",
            "皮衣",
            "旗袍",
            "情趣内衣",
            "热裤",
            "肉丝",
            "乳胶衣",
            "丧服",
            "圣诞装",
            "兽耳",
            "束身衣",
            "水手服",
            "睡衣",
            "丝袜",
            "死库水",
            "体操服",
            "兔女郎",
            "完全着衣",
            "网袜",
            "围裙",
            "猥亵穿着",
            "巫女服",
            "小腿袜",
            "校服",
            "性感睡衣",
            "修女服",
            "眼镜",
            "眼罩",
            "医生制服",
            "泳装",
            "瑜伽服",
            "渔网袜",
            "浴衣",
            "运动服装",
            "长靴",
            "真空",
            "制服",
            "中国服装",
            "足袋",
            "作业服",
        ],
    },
]

def clean_text(value):
    text = str(value or "")
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    return text


def clean_episode_name(value):
    text = clean_text(value)
    text = text.replace("$", "")
    text = text.replace("#", "")
    if not text:
        text = "正片"
    return text


def format_remarks(meta):
    text = clean_text(meta)
    if text:
        return "蝴蝶影视 | " + text
    return "蝴蝶影视"


class Spider(BaseSpider):
    def __init__(self):
        super(Spider, self).__init__()
        self.siteUrl = DEFAULT_HOST
        self.brandActor = "🦋 TG群: @tvshare23"
        self.brandDirector = "🦋 蝴蝶影视"
        self._ua = DEFAULT_UA
        self.options = {}

    def init(self, extend=""):
        if isinstance(extend, dict):
            self.options = extend
        elif extend:
            text = str(extend)
            text = text.strip()
            if text.startswith("{"):
                try:
                    self.options = json.loads(text)
                except Exception:
                    self.options = {}
            elif text.startswith("http"):
                self.options = {
                    "host": text,
                }
        host = ""
        if isinstance(self.options, dict):
            host = str(self.options.get("host") or "")
        host = host.strip()
        if host.startswith("http"):
            host = host.rstrip("/")
            self.siteUrl = host
        return None

    def isVideoFormat(self, url):
        text = str(url or "")
        low = text.lower()
        if ".m3u8" in low:
            return True
        if ".mp4" in low:
            return True
        return False

    def manualVideoCheck(self):
        return False

    def destroy(self):
        self.options = {}

    def _headers(self):
        headers = {
            "User-Agent": self._ua,
            "Referer": self.siteUrl + "/video/list",
            "Accept": "*/*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Connection": "keep-alive",
        }
        return headers

    def _fetch(self, path):
        if path.startswith("http"):
            url = path
        else:
            url = self.siteUrl + path
        last_error = ""
        for attempt in range(2):
            try:
                resp = self.net.req(
                    url,
                    {
                        "headers": self._headers(),
                        "timeout": TIMEOUT_MS,
                        "buffer": 3,
                    },
                )
            except Exception as exc:
                last_error = str(exc)
                continue
            if resp.get("error"):
                last_error = str(resp.get("error"))
                continue
            code = resp.get("code", 0)
            raw = resp.get("content", b"")
            if isinstance(raw, str):
                raw = raw.encode("utf-8")
            if code == 400 or code == 404:
                return {
                    "code": code,
                    "text": "",
                    "bytes": b"",
                }
            if not 200 <= code < 300:
                last_error = "HTTP %s" % code
                continue
            text = raw.decode("utf-8", errors="ignore")
            return {
                "code": code,
                "text": text,
                "bytes": raw,
            }
        raise RuntimeError("站方请求失败，请稍后重试或更换主站节点：" + last_error)

    def _fetch_json(self, path):
        result = self._fetch(path)
        if result["code"] != 200:
            raise RuntimeError("站方列表接口异常，请稍后重试或更换主站节点")
        data = json.loads(result["text"])
        if not isinstance(data, dict):
            raise RuntimeError("站方列表接口异常，请稍后重试或更换主站节点")
        if data.get("result") != "success":
            raise RuntimeError("站方列表接口异常，请稍后重试或更换主站节点")
        model = data.get("model")
        if not isinstance(model, dict):
            raise RuntimeError("站方列表接口异常，请稍后重试或更换主站节点")
        return model

    def _pic(self, url):
        text = clean_text(url)
        if not text:
            return ""
        if text.startswith("//"):
            text = "https:" + text
        if not text.startswith("http"):
            return ""
        params = {
            "type": "img",
            "url": text,
        }
        return self.proxyUrl(params)

    def _video_card(self, video):
        video_id = str(video.get("id") or "")
        title = clean_text(video.get("title"))
        if not video_id or not title:
            return None
        meta_parts = []
        duration = clean_text(video.get("durationFormat"))
        if duration:
            meta_parts.append(duration)
        if video.get("uncensored") == 1:
            meta_parts.append("无码")
        if video.get("vip"):
            meta_parts.append("VIP")
        meta = " · ".join(meta_parts)
        card = {
            "vod_id": video_id,
            "vod_name": title,
            "vod_pic": self._pic(video.get("coverUrl")),
            "vod_remarks": format_remarks(meta),
            "style": {
                "type": "rect",
                "ratio": 1.78,
            },
        }
        return card

    def _load_cards(self, page, category_value, extend):
        query = []
        query.append("page=" + urllib.parse.quote(str(page)))
        query.append("size=" + urllib.parse.quote(str(PAGE_SIZE)))
        if category_value:
            query.append("includeCategories=" + urllib.parse.quote(category_value))
        chosen = extend or {}
        order = str(chosen.get("order") or "")
        if order:
            query.append("orderType=" + urllib.parse.quote(order))
        uncensored = chosen.get("uncensored")
        if uncensored is not None and str(uncensored) != "":
            query.append("uncensored=" + urllib.parse.quote(str(uncensored)))
        days = str(chosen.get("days") or "")
        if days:
            query.append("days=" + urllib.parse.quote(days))
        tags = []
        for index in range(len(TAG_GROUPS)):
            value = chosen.get("tag" + str(index))
            if value:
                tags.append(str(value))
        if tags:
            joined = ",".join(tags)
            query.append("includeTags=" + urllib.parse.quote(joined))
        path = "/video/load?" + "&".join(query)
        model = self._fetch_json(path)
        raw_list = model.get("data") or []
        cards = []
        for video in raw_list:
            card = self._video_card(video)
            if card:
                cards.append(card)
        total = model.get("totalCount")
        try:
            total = int(total)
        except Exception:
            total = len(cards)
        pagecount = int(math.ceil(total / float(PAGE_SIZE)))
        if pagecount < 1:
            pagecount = 1
        result = {
            "list": cards,
            "page": page,
            "pagecount": pagecount,
            "limit": PAGE_SIZE,
            "total": total,
        }
        return result

    def _parse_video_cards(self, text):
        cards = []
        seen = {}
        pattern = r'href="/video/intro\?id=(\d+)"[\s\S]*?<div class="cn-poster__fb"[^>]*>([^<]+)</div>\s*<img src="([^"]+)"'
        for match in re.finditer(pattern, text):
            video_id = match.group(1)
            if video_id in seen:
                continue
            seen[video_id] = True
            title = clean_text(match.group(2))
            if not title:
                continue
            card = {
                "vod_id": video_id,
                "vod_name": title,
                "vod_pic": self._pic(match.group(3)),
                "vod_remarks": format_remarks(""),
                "style": {
                    "type": "rect",
                    "ratio": 1.78,
                },
            }
            cards.append(card)
        return cards

    def _parse_people_cards(self, text, kind):
        cards = []
        chunks = re.split(r"(?=data-name=)", text)
        for chunk in chunks:
            if not chunk.startswith("data-name="):
                continue
            head = re.match(r'data-name="([^"]+)"[^>]*href="/video/(?:actress|author)\?id=(\d+)"', chunk)
            if not head:
                continue
            name = clean_text(head.group(1))
            person_id = head.group(2)
            piece = chunk[:2000]
            img = re.search(r'<img src="([^"]*)"', piece)
            poster = ""
            if img:
                poster = img.group(1)
            counts = re.findall(r'<span class="cn-pcard__ct[^"]*">([^<]+)</span>', piece)
            meta_parts = []
            for count_text in counts:
                cleaned = clean_text(count_text)
                if cleaned:
                    meta_parts.append(cleaned)
            meta = " · ".join(meta_parts)
            card = {
                "vod_id": kind + ":" + person_id,
                "vod_name": name,
                "vod_pic": self._pic(poster),
                "vod_tag": "folder",
                "vod_remarks": format_remarks(meta),
                "style": {
                    "type": "oval",
                    "ratio": 1.0,
                },
            }
            cards.append(card)
        return cards

    def _slice_page(self, cards, page):
        total = len(cards)
        pagecount = int(math.ceil(total / float(PAGE_SIZE)))
        if pagecount < 1:
            pagecount = 1
        start = (page - 1) * PAGE_SIZE
        end = start + PAGE_SIZE
        page_cards = cards[start:end]
        result = {
            "list": page_cards,
            "page": page,
            "pagecount": pagecount,
            "limit": PAGE_SIZE,
            "total": total,
        }
        return result

    def _filter_group(self, key, name, options, init):
        values = []
        for option in options:
            item = {
                "n": option[1],
                "v": option[0],
            }
            values.append(item)
        group = {
            "key": key,
            "name": name,
            "init": init,
            "value": values,
        }
        return group

    def _video_filters(self):
        groups = []
        order_options = [
            ("", "默认"),
            ("2", "最新"),
            ("3", "观看最多"),
            ("4", "收藏最多"),
            ("5", "评分最高"),
            ("8", "评论最多"),
        ]
        groups.append(self._filter_group("order", "排序", order_options, ""))
        uncensored_options = [
            ("", "全部"),
            ("1", "无码"),
            ("0", "有码"),
        ]
        groups.append(self._filter_group("uncensored", "有码无码", uncensored_options, ""))
        days_options = [
            ("", "全部时间"),
            ("7", "近7天"),
            ("30", "近30天"),
            ("180", "近180天"),
        ]
        groups.append(self._filter_group("days", "时间", days_options, ""))
        for index in range(len(TAG_GROUPS)):
            group = TAG_GROUPS[index]
            options = [
                ("", "全部"),
            ]
            for tag in group["tags"]:
                options.append((tag, tag))
            key = "tag" + str(index)
            groups.append(self._filter_group(key, group["name"], options, ""))
        return groups

    def _rank_filters(self):
        groups = []
        board_options = [
            ("1", "观看榜"),
            ("2", "收藏榜"),
            ("3", "评论榜"),
            ("4", "打赏榜"),
        ]
        groups.append(self._filter_group("board", "榜单", board_options, "1"))
        period_options = [
            ("0", "全部"),
            ("1", "本周"),
            ("2", "本月"),
            ("3", "本季"),
            ("4", "本年"),
        ]
        groups.append(self._filter_group("period", "周期", period_options, "0"))
        return groups

    def _people_filters(self):
        sort_options = [
            ("1", "人气热度"),
            ("2", "作品数量"),
            ("3", "最新更新"),
        ]
        groups = [
            self._filter_group("sort", "排序", sort_options, "1"),
        ]
        return groups

    def homeContent(self, filter):
        classes = []
        for category in CATEGORIES:
            item = {
                "type_id": category["type_id"],
                "type_name": category["type_name"],
            }
            classes.append(item)
        result = {
            "class": classes,
        }
        if filter:
            filters = {}
            video_ids = [
                "all",
                "rihan",
                "guochan",
                "oumei",
                "ai",
                "hdongman",
            ]
            for type_id in video_ids:
                filters[type_id] = self._video_filters()
            filters["rank"] = self._rank_filters()
            filters["actress"] = self._people_filters()
            filters["authors"] = self._people_filters()
            result["filters"] = filters
        return result

    def homeVideoContent(self):
        result = self._load_cards(1, "", {})
        return {
            "list": result["list"],
        }

    def categoryContent(self, tid, pg, filter, extend):
        try:
            page = int(pg)
        except Exception:
            page = 1
        if page < 1:
            page = 1
        chosen = extend
        if isinstance(chosen, str):
            try:
                chosen = json.loads(chosen)
            except Exception:
                chosen = {}
        if not isinstance(chosen, dict):
            chosen = {}
        type_id = str(tid or "all")
        if type_id == "rank":
            board = str(chosen.get("board") or "1")
            period = str(chosen.get("period") or "0")
            path = "/video/rank?board=" + urllib.parse.quote(board)
            path = path + "&period=" + urllib.parse.quote(period)
            fetched = self._fetch(path)
            if fetched["code"] != 200:
                raise RuntimeError("站方排行榜页面异常，请稍后重试或更换主站节点")
            cards = self._parse_video_cards(fetched["text"])
            return self._slice_page(cards, page)
        if type_id == "actress" or type_id == "authors":
            sort = str(chosen.get("sort") or "1")
            if type_id == "actress":
                path = "/actress?sort=" + urllib.parse.quote(sort)
                kind = "actress"
            else:
                path = "/authors?sort=" + urllib.parse.quote(sort)
                kind = "author"
            fetched = self._fetch(path)
            if fetched["code"] != 200:
                raise RuntimeError("站方排行榜页面异常，请稍后重试或更换主站节点")
            cards = self._parse_people_cards(fetched["text"], kind)
            return self._slice_page(cards, page)
        if type_id.startswith("actress:") or type_id.startswith("author:"):
            parts = type_id.split(":", 1)
            path = "/video/" + parts[0]
            path = path + "?id=" + urllib.parse.quote(parts[1])
            path = path + "&page=" + urllib.parse.quote(str(page))
            fetched = self._fetch(path)
            if fetched["code"] != 200:
                raise RuntimeError("站方作品集页面异常，请稍后重试或更换主站节点")
            cards = self._parse_video_cards(fetched["text"])
            pagecount = page
            if len(cards) >= PAGE_SIZE:
                pagecount = page + 1
            result = {
                "list": cards,
                "page": page,
                "pagecount": pagecount,
                "limit": PAGE_SIZE,
                "total": len(cards),
            }
            return result
        if type_id == "tags":
            cards = []
            for group in TAG_GROUPS:
                for tag in group["tags"]:
                    card = {
                        "vod_id": "tag:" + tag,
                        "vod_name": tag,
                        "vod_pic": "",
                        "vod_tag": "folder",
                        "vod_remarks": format_remarks(group["name"]),
                        "style": {
                            "type": "rect",
                            "ratio": 1.78,
                        },
                    }
                    cards.append(card)
            return self._slice_page(cards, page)
        if type_id.startswith("tag:"):
            tag_value = type_id[4:]
            chosen = {
                "tag0": tag_value,
            }
            return self._load_cards(page, "", chosen)
        category_value = ""
        for category in CATEGORIES:
            if category["type_id"] == type_id:
                category_value = category["value"]
        return self._load_cards(page, category_value, chosen)

    def _intro(self, video_id):
        path = "/video/intro?id=" + urllib.parse.quote(str(video_id))
        fetched = self._fetch(path)
        if fetched["code"] != 200:
            return None
        text = fetched["text"]
        title_match = re.search(r'<meta property="og:title" content="([^"]+)"', text)
        if not title_match:
            title_match = re.search(r"<title>([^<]+)</title>", text)
        title = ""
        if title_match:
            title = clean_text(title_match.group(1))
            title = re.sub(r"\s*-\s*在线观看.*$", "", title)
            title = title.strip()
        if not title or title.startswith("404"):
            return None
        poster = ""
        poster_match = re.search(r'<img src="(https://[^"]+/image/cover/[^"]+)"', text)
        if poster_match:
            poster = poster_match.group(1)
        media = ""
        media_match = re.search(r'https://[^\s"\'<>]+\.m3u8[^\s"\'<>]*', text)
        if media_match:
            media = media_match.group(0)
        plain = re.sub(r"<[^>]+>", " ", text)
        plain = html.unescape(plain)
        plain = re.sub(r"\s+", " ", plain)
        number = ""
        number_match = re.search(r"番号\s+(\S+(?:\s+\S+)?)\s+类型", plain)
        if number_match:
            number = clean_text(number_match.group(1))
        category = ""
        category_match = re.search(r"类型\s+(\S+)\s+片商", plain)
        if category_match:
            category = clean_text(category_match.group(1))
        authors = ""
        authors_match = re.search(r"片商\s+(?:\S\s+)?(\S+)\s+剧情简介", plain)
        if authors_match:
            authors = clean_text(authors_match.group(1))
        brief = ""
        brief_match = re.search(r"剧情简介\s+(.+?)\s+#", plain)
        if brief_match:
            brief = clean_text(brief_match.group(1))
            if brief == "暂无简介":
                brief = ""
        tags = re.findall(r"#([^\s#]+)", plain)
        related = self._parse_video_cards(text)
        related = [card for card in related if card["vod_id"] != str(video_id)]
        info = {
            "id": str(video_id),
            "title": title,
            "poster": poster,
            "media": media,
            "number": number,
            "category": category,
            "authors": authors,
            "brief": brief,
            "tags": tags[:10],
            "related": related[:8],
        }
        return info

    def _detail_one(self, video_id):
        info = self._intro(video_id)
        if not info:
            return None
        lines = []
        lines.append("🦋 蝴蝶影视交流群: @tvshare23")
        lines.append("当前主站: " + self.siteUrl)
        lines.append("━" * 28)
        lines.append("标题：" + info["title"])
        if info["category"]:
            lines.append("分类：" + info["category"])
        lines.append("片源：UAA有爱爱")
        lines.append("编号：" + info["id"])
        if info["number"]:
            lines.append("番号：" + info["number"])
        if info["authors"]:
            lines.append("片商：" + info["authors"])
        if info["tags"]:
            shown = info["tags"][:6]
            lines.append("标签：" + "、".join(shown))
        if info["brief"]:
            brief = info["brief"][:300]
            lines.append(brief)
        if info["related"]:
            names = []
            for card in info["related"][:6]:
                names.append(card["vod_name"])
            lines.append("相关推荐：" + "、".join(names))
        content = "\n".join(lines)
        content = content.replace("导演", "")
        play_value = info["media"]
        if not play_value:
            play_value = info["id"]
        play_from = "蝴蝶专线"
        play_url = "正片$" + play_value
        if info["related"]:
            episodes = []
            for card in info["related"]:
                name = clean_episode_name(card["vod_name"])
                episodes.append(name + "$" + card["vod_id"])
            play_from = play_from + "$$$相关推荐"
            play_url = play_url + "$$$" + "#".join(episodes)
        pic = self._pic(info["poster"])
        raw_pic = clean_text(info["poster"])
        vod = {
            "vod_id": info["id"],
            "vod_name": info["title"],
            "vod_pic": pic,
            "vod_bg": raw_pic,
            "vod_background": raw_pic,
            "vod_banner": raw_pic,
            "vod_actor": self.brandActor,
            "vod_director": self.brandDirector,
            "vod_remarks": format_remarks(info["number"]),
            "vod_content": content,
            "vod_play_from": play_from,
            "vod_play_url": play_url,
            "style": {
                "type": "rect",
                "ratio": 1.78,
            },
        }
        return vod

    def detailContent(self, ids):
        if not ids:
            return {
                "list": [],
            }
        vods = []
        for video_id in ids:
            vod = self._detail_one(str(video_id))
            if not vod:
                result = {
                    "list": [],
                    "msg": "未找到该影片，站方详情页无数据，请稍后重试或更换主站节点",
                }
                return result
            vods.append(vod)
        return {
            "list": vods,
        }

    def playerContent(self, flag, id, vipFlags):
        value = str(id or "")
        value = value.strip()
        media = ""
        if value.startswith("http"):
            media = value
        elif value.isdigit():
            info = self._intro(value)
            if info:
                media = info["media"]
        if not media:
            result = {
                "parse": 0,
                "url": "",
                "msg": "未解析到播放直链，该片可能需要登录或会员，请在原站确认",
            }
            return result
        if ".m3u8" not in media.lower():
            if "?" in media:
                media = media + "&format=.m3u8"
            else:
                media = media + "?format=.m3u8"
        headers = {
            "User-Agent": self._ua,
            "Referer": self.siteUrl + "/",
            "Origin": self.siteUrl,
        }
        result = {
            "parse": 0,
            "url": media,
            "header": headers,
        }
        return result

    def searchContent(self, key, quick, pg="1"):
        try:
            page = int(pg)
        except Exception:
            page = 1
        if page < 1:
            page = 1
        keyword = clean_text(key)
        if not keyword:
            result = {
                "list": [],
                "page": page,
                "pagecount": 1,
                "limit": PAGE_SIZE,
                "total": 0,
            }
            return result
        lowered = keyword.lower()
        matched = []
        start_page = (page - 1) * 5 + 1
        for offset in range(5):
            path = "/video/load?page=" + str(start_page + offset)
            path = path + "&size=" + str(PAGE_SIZE)
            model = self._fetch_json(path)
            raw_list = model.get("data") or []
            for video in raw_list:
                haystack_parts = [
                    str(video.get("title") or ""),
                    str(video.get("number") or ""),
                    str(video.get("authors") or ""),
                    str(video.get("actress") or ""),
                ]
                haystack = " ".join(haystack_parts)
                haystack = haystack.lower()
                if lowered in haystack:
                    card = self._video_card(video)
                    if card:
                        matched.append(card)
            if len(matched) >= PAGE_SIZE:
                break
        pagecount = page
        if len(matched) >= PAGE_SIZE:
            pagecount = page + 1
        result = {
            "list": matched,
            "page": page,
            "pagecount": pagecount,
            "limit": PAGE_SIZE,
            "total": len(matched),
        }
        return result

    def action(self, action):
        return {
            "msg": "ok",
        }

    def liveContent(self, url=""):
        return ""

    def proxy(self, params):
        if not isinstance(params, dict):
            return [404, "text/plain", b"not found"]
        if params.get("type") != "img":
            return [404, "text/plain", b"not found"]
        url = str(params.get("url") or "")
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https":
            return [404, "text/plain", b"not found"]
        if not parsed.hostname:
            return [404, "text/plain", b"not found"]
        if parsed.username or parsed.password:
            return [404, "text/plain", b"not found"]
        host = parsed.hostname
        if host == "localhost" or host == "127.0.0.1":
            return [404, "text/plain", b"not found"]
        fetched = self._fetch(url)
        if fetched["code"] != 200:
            return [404, "text/plain", b"not found"]
        raw = fetched["bytes"]
        if len(raw) > 20 * 1024 * 1024:
            return [404, "text/plain", b"too large"]
        mime = ""
        if raw.startswith(b"\xff\xd8\xff"):
            mime = "image/jpeg"
        elif raw.startswith(b"\x89PNG"):
            mime = "image/png"
        elif raw.startswith(b"GIF8"):
            mime = "image/gif"
        elif raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
            mime = "image/webp"
        if not mime:
            return [404, "text/plain", b"not image"]
        return [200, mime, raw]
