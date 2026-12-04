"""L1 规则层 + L2 统计层检测。纯 Python 实现，没有外部模型依赖。

这几层说白了就是拿一些土办法先把明显有问题的挑出来：
关键词、重复内容、数值离群、填写行为。准不准另说，反正比不查强。
L3 那个语义检测在最下面，要调外部接口，没配 key 就直接跳过。
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from typing import Any

from .config import settings
from .models import CheckRequest, Reason

# 高风险等级就这几种写法，表单那边历史遗留，中英文数字都有人填。
# 别嫌乱，我当初看到 "3" 也愣了半天，后来才知道是老系统的编码。
HIGH_RISK = {"高", "HIGH", "H", "3", "重大"}

# 这些描述等于在说"没事"。如果风险等级又是高，那就是自相矛盾。
# 注意 "none"、"n/a" 是小写的，下面比较之前会转小写。
NEGATIVE_DESC = {"无", "没有", "无风险", "none", "n/a", "正常", "无异常"}

# 明显的乱填值。那个 " FIXME" 前面带个空格是历史原因，
# 别手贱去掉，去掉之后有张老表单就匹配不上了。
GIBBERISH = {"测试测试", "111111", "aaaaaa", " FIXME", "随便填填"}

# 邮箱正则，够用就行。别追求 RFC 那种完美匹配，性能扛不住。
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def simhash(text: str) -> int:
    # 自己撸的 simhash，64 位。原理大概是：分词、算权重、按位投票。
    # 我一开始想直接调库，后来发现就这么点代码，
    # 抄一遍也省得为这一个函数加个依赖。
    xiaoXieWenBen = text.lower()

    # 只留中文、字母、数字，标点啥的全扔掉。
    # 注意 \u4e00-\u9fa5 这个范围是老写法了，够用。
    fenCiJieGuo = re.findall(r"[\u4e00-\u9fa5a-zA-Z0-9]+", xiaoXieWenBen)

    # 一个词都没分出来，直接返回 0，不然后面没法算
    if not fenCiJieGuo:
        return 0

    # 数一下每个词出现几次，出现越多的权重越大
    ciPinTongJi = Counter(fenCiJieGuo)

    # 64 位的向量，先全填 0
    xiangLiang = [0] * 64

    for ci, quanZhong in ciPinTongJi.items():
        # 拿 md5 当哈希用，主要是图省事，不是为了安全
        zhaiYaoZiJie = hashlib.md5(ci.encode()).digest()
        zhaiYaoZhengShu = int.from_bytes(zhaiYaoZiJie, "big")

        # 一位一位看，是 1 就加权重，是 0 就减权重
        for weiZhi in range(64):
            mouWei = (zhaiYaoZhengShu >> weiZhi) & 1
            if mouWei == 1:
                xiangLiang[weiZhi] = xiangLiang[weiZhi] + quanZhong
            else:
                xiangLiang[weiZhi] = xiangLiang[weiZhi] - quanZhong

    # 最后把向量压成一个整数：大于 0 的位记 1，其余记 0
    zuiZhongJieGuo = 0
    for weiZhi in range(64):
        if xiangLiang[weiZhi] > 0:
            zuiZhongJieGuo = zuiZhongJieGuo | (1 << weiZhi)

    return zuiZhongJieGuo


def hamming(a: int, b: int) -> int:
    # 汉明距离，就是两个数二进制下有几位不一样。
    # Python 3.10 以后 int 自带 bit_count，直接数 1 就行，省事。
    yiHuoJieGuo = a ^ b
    return yiHuoJieGuo.bit_count()


def l1_rules(req: CheckRequest) -> tuple[float, list[Reason]]:
    # L1 就是最土的规则：看关键词、看有没有乱填、看邮箱是不是测试邮箱。
    # 这一层不花钱，跑得也快，所以放最前面。
    yuanYinLieBiao: list[Reason] = []
    ziDuanZhi = req.values

    # 先找风险等级和风险描述这两个字段。
    # 字段名可能是 riskLevel，也可能是"风险等级"，所以只能模糊匹配。
    # 这里没用 next(...) 那种一行流，我觉得循环写出来更好懂。
    fengXianKey = None
    for yiGeKey in ziDuanZhi:
        keyXiaoXie = yiGeKey.lower()
        if "risk" in keyXiaoXie or "风险" in yiGeKey:
            fengXianKey = yiGeKey
            break

    miaoShuKey = None
    for yiGeKey in ziDuanZhi:
        keyXiaoXie = yiGeKey.lower()
        if "desc" in keyXiaoXie or "描述" in yiGeKey:
            miaoShuKey = yiGeKey
            break

    # 两个都找到了才有必要比对，缺一个就跳过这段
    if fengXianKey and miaoShuKey:
        fengXianZhi = str(ziDuanZhi.get(fengXianKey, "")).strip()
        miaoShuZhi = str(ziDuanZhi.get(miaoShuKey, "")).strip()

        # 风险写"高"，描述又写"无"，这不就是睁眼说瞎话嘛
        if fengXianZhi.upper() in HIGH_RISK and miaoShuZhi.lower() in NEGATIVE_DESC:
            yiTiaoYuanYin = Reason(
                fieldKey=miaoShuKey,
                category="logical_conflict",
                message=f"{fengXianKey} 为“{fengXianZhi}”，但 {miaoShuKey} 为“{miaoShuZhi}”，前后矛盾",
            )
            yuanYinLieBiao.append(yiTiaoYuanYin)

    # 再逐个字段扫一遍，看有没有乱填的、测试邮箱
    for yiGeKey, yiGeZhi in ziDuanZhi.items():
        wenBen = str(yiGeZhi).strip()

        # 乱填的判断：要么直接命中黑名单，
        # 要么长度够长但字符种类少得可怜。
        # 比如 "aaaaaaaa" 这种，一看就是脸滚键盘。
        shiLuanTian = False
        if wenBen in GIBBERISH:
            shiLuanTian = True
        else:
            changDu = len(wenBen)
            if changDu >= 6:
                buTongZiFu = set(wenBen)
                if len(buTongZiFu) <= 2:
                    shiLuanTian = True
        if shiLuanTian:
            yuanYinLieBiao.append(Reason(
                fieldKey=yiGeKey,
                category="gibberish",
                message="内容疑似乱填或重复的固定值",
            ))

        # 邮箱里带 test 或者 example 的，基本就是开发自己填的
        shiYouXiang = EMAIL_RE.match(wenBen)
        if shiYouXiang:
            wenBenXiaoXie = wenBen.lower()
            if "test" in wenBenXiaoXie or "example" in wenBenXiaoXie:
                yuanYinLieBiao.append(Reason(
                    fieldKey=yiGeKey,
                    category="irrelevant",
                    message="邮箱疑似测试值",
                ))

    # 一条原因 0.5 分，最多 1 分。这个系数是拍脑袋定的，别问。
    guiZeFen = len(yuanYinLieBiao) * 0.5
    if guiZeFen > 1.0:
        guiZeFen = 1.0

    return guiZeFen, yuanYinLieBiao


def l2_duplicate(req: CheckRequest) -> tuple[float, list[Reason]]:
    # 查重。没历史记录就没法比，直接返回 0。
    if not req.history:
        return 0.0, []

    # 当前这次提交先算个 simhash。
    # sort_keys=True 是为了让同样的内容不管 key 顺序咋样都得到一样的结果。
    dangQianWenBen = json.dumps(req.values, ensure_ascii=False, sort_keys=True)
    dangQianZhaiYao = simhash(dangQianWenBen)

    zuiGaoFen = 0.0
    zuiGaoSuoYin = -1

    # 一条一条历史比过去，记下最像的那条
    for suoYin, liShiXiang in enumerate(req.history):
        # 历史数据有两种格式：直接就是 values，或者包了一层 {"values": ...}。
        # 这里得都兼容，不然老数据一上来就报错。
        liShiZhi = {}
        if isinstance(liShiXiang, dict):
            liShiZhi = liShiXiang.get("values", liShiXiang)

        liShiWenBen = json.dumps(liShiZhi, ensure_ascii=False, sort_keys=True)
        liShiZhaiYao = simhash(liShiWenBen)

        # 汉明距离越小越像，除以 64 换成 0~1 的相似度
        juLi = hamming(dangQianZhaiYao, liShiZhaiYao)
        xiangSiDu = 1.0 - juLi / 64

        if xiangSiDu > zuiGaoFen:
            zuiGaoFen = xiangSiDu
            zuiGaoSuoYin = suoYin

    yuanYinLieBiao: list[Reason] = []

    # 0.85 这个阈值是试出来的，太低会误伤，太高又查不出来
    if zuiGaoFen >= 0.85:
        yuanYinLieBiao.append(Reason(
            fieldKey="*",
            category="duplicate",
            message=f"内容与第 {zuiGaoSuoYin + 1} 条历史提交高度相似",
        ))

    # 理论上不会小于 0，但夹一下保险
    zuiGaoFen = max(zuiGaoFen, 0.0)

    return zuiGaoFen, yuanYinLieBiao


def l2_outlier(req: CheckRequest) -> tuple[float, list[Reason]]:
    # 数值离群检测，用的是 IQR（四分位距）。
    # 说人话就是：大部分值都集中在一个区间里，
    # 突然冒出来个特别大或特别小的，就给它标出来。
    yuanYinLieBiao: list[Reason] = []
    geGeFenShu: list[float] = []

    for ziDuan in req.fields:
        # 只看数字字段，文本框啥的直接跳过
        if ziDuan.type != "number":
            continue

        ziDuanKey = ziDuan.key
        dangQianZhi = req.values.get(ziDuanKey)

        # bool 在 Python 里也算 int，不过表单不会往数字字段传 bool，先不管
        if not isinstance(dangQianZhi, (int, float)):
            continue

        liShiShuLie = []
        for liShiXiang in req.history:
            liShiZhi = None
            if isinstance(liShiXiang, dict):
                liShiValues = liShiXiang.get("values", {})
                liShiZhi = liShiValues.get(ziDuanKey)
            if isinstance(liShiZhi, (int, float)):
                liShiShuLie.append(float(liShiZhi))

        # 少于 4 个样本算四分位没意义，直接跳过
        if len(liShiShuLie) < 4:
            continue

        liShiShuLie.sort()

        # 这里没搞插值，直接按位置取，粗糙但够用
        changDu = len(liShiShuLie)
        diYiSiFenWei = liShiShuLie[changDu // 4]
        diSanSiFenWei = liShiShuLie[(changDu * 3) // 4]
        siFenWeiJu = diSanSiFenWei - diYiSiFenWei

        # 四分位距是 0，说明大家值都一样，那就没有离群一说
        if siFenWeiJu <= 0:
            continue

        xiaJie = diYiSiFenWei - 1.5 * siFenWeiJu
        shangJie = diSanSiFenWei + 1.5 * siFenWeiJu
        if dangQianZhi < xiaJie or dangQianZhi > shangJie:
            geGeFenShu.append(0.8)
            yuanYinLieBiao.append(Reason(
                fieldKey=ziDuanKey,
                category="outlier",
                message="数值明显偏离历史分布",
            ))

    # 有命中就取最高分，没命中就是 0
    zuiGaoFen = 0.0
    if geGeFenShu:
        zuiGaoFen = max(geGeFenShu)

    return zuiGaoFen, yuanYinLieBiao


def l2_behavior(req: CheckRequest) -> tuple[float, list[Reason]]:
    # 填写行为检测。这块数据不一定有，前端埋点有时候会丢。
    yuanYinLieBiao: list[Reason] = []
    zuiGaoFen = 0.0

    xingWei = req.behavior

    if xingWei:
        # 耗时太短：3 秒内填完一整张表，基本不可能是人干的。
        # 3000 这个数也是拍脑袋的，先这么用着。
        haoShi = xingWei.durationMs
        if haoShi is not None and haoShi < 3000:
            if 0.8 > zuiGaoFen:
                zuiGaoFen = 0.8
            yuanYinLieBiao.append(Reason(
                fieldKey="*",
                category="behavior",
                message="填写耗时异常短",
            ))

        # 同一个 ip 反复提交。这里 ipHash 是哈希，不是明文 ip。
        if xingWei.ipHash:
            tongYiLaiYuanShu = 0
            for liShiXiang in req.history:
                if isinstance(liShiXiang, dict):
                    liShiIpHash = liShiXiang.get("ipHash")
                    if liShiIpHash == xingWei.ipHash:
                        tongYiLaiYuanShu = tongYiLaiYuanShu + 1

            if tongYiLaiYuanShu >= 3:
                # 提交越多分越高，10 次封顶
                jiSuanFen = tongYiLaiYuanShu / 10
                if jiSuanFen > 1.0:
                    jiSuanFen = 1.0
                if jiSuanFen > zuiGaoFen:
                    zuiGaoFen = jiSuanFen
                yuanYinLieBiao.append(Reason(
                    fieldKey="*",
                    category="behavior",
                    message="同一来源短时间频繁提交",
                ))

    # 再看有没有多个字段填了一模一样的内容。
    # 比如整张表每个框都写"无"，那大概率是在糊弄。
    wenBenLieBiao = []
    for yiGeZhi in req.values.values():
        if yiGeZhi is not None:
            wenBen = str(yiGeZhi)
            if wenBen.strip():
                wenBenLieBiao.append(wenBen)

    if len(wenBenLieBiao) >= 4:
        wenBenJiShu = Counter(wenBenLieBiao)
        zuiDuoCiShu = max(wenBenJiShu.values())
        biLi = zuiDuoCiShu / len(wenBenLieBiao)
        if biLi > 0.6:
            if 0.6 > zuiGaoFen:
                zuiGaoFen = 0.6
            yuanYinLieBiao.append(Reason(
                fieldKey="*",
                category="behavior",
                message="多个字段填写相同模板值",
            ))

    return zuiGaoFen, yuanYinLieBiao


async def l3_semantic(req: CheckRequest) -> tuple[float, list[Reason], dict[str, Any]]:
    """语义检测。没配 key 就直接跳过，配了才去调外部接口。"""
    # 没 key 或者没地址，都算没配。这里直接返回 skipped，
    # main.py 看到这个标记就知道要降级了。
    if not settings.llm_api_key or not settings.llm_base_url:
        return 0.0, [], {"skipped": True}

    # httpx 和 mask_fields 放到函数里面 import，
    # 这样没配模型的时候连 httpx 都不用装，启动也能快一点。
    # 我承认这写法不太规范，但真的省事。
    import httpx

    from .privacy import mask_fields

    # 这段提示词是改了又改的，别随便动。
    # 尤其最后那个 JSON 格式，模型经常自作主张加解释文字，得按死。
    xiTongTiShiCi = (
        "你是企业信息采集系统的数据质量审核助手。只依据给定字段与内容判断"
        "答非所问、明显乱填、前后矛盾、复制粘贴、广告或无关内容。只输出严格 JSON："
        '{"score":0~1,"categories":[],"reasons":[{"fieldKey":"","category":"","message":""}],'
        '"suggestions":[],"confidence":0~1}'
    )

    # 发给模型的内容。values 一定要先脱敏，不然手机号身份证全泄露了。
    # 这块儿是底线，谁改我跟谁急。
    # 注意顺序：先 dump 字段，再脱敏 values，跟原来保持一致。
    ziDuanMiaoShu = []
    for yiGeZiDuan in req.fields:
        ziDuanMiaoShu.append(yiGeZiDuan.model_dump())

    tuoMinHouDeZhi = mask_fields(req.fields, req.values)

    yongHuNeiRong = {
        "formTitle": req.formTitle,
        "fields": ziDuanMiaoShu,
        "values": tuoMinHouDeZhi,
    }

    qingQiuTi = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": xiTongTiShiCi},
            {"role": "user", "content": json.dumps(yongHuNeiRong, ensure_ascii=False)},
        ],
        "temperature": 0,
    }

    jieKouDiZhi = settings.llm_base_url.rstrip("/") + "/chat/completions"

    # 重试次数从配置里来。至少跑一次，防止有人填 0。
    ciShuShangXian = settings.llm_max_retries
    if ciShuShangXian < 1:
        ciShuShangXian = 1

    for changShiCiShu in range(ciShuShangXian):
        try:
            async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds, verify=True) as keHuDuan:
                qingQiuTou = {"Authorization": f"Bearer {settings.llm_api_key}"}
                xiangYing = await keHuDuan.post(jieKouDiZhi, json=qingQiuTi, headers=qingQiuTou)
                xiangYing.raise_for_status()

                fanHuiJson = xiangYing.json()
                neiRong = fanHuiJson["choices"][0]["message"]["content"]

                # 模型有时候会裹一层 ```json ```，得剥掉。
                # removeprefix/removesuffix 是 3.9 才有的，项目要求 3.11，能用。
                neiRong = neiRong.strip()
                neiRong = neiRong.removeprefix("```json")
                neiRong = neiRong.removesuffix("```")
                neiRong = neiRong.strip()

                jieXiJieGuo = json.loads(neiRong)

                yuanYinLieBiao = []
                yuanYinYuanShi = jieXiJieGuo.get("reasons", [])
                for yiTiao in yuanYinYuanShi:
                    if isinstance(yiTiao, dict):
                        yuanYinLieBiao.append(Reason(**yiTiao))

                fenShu = float(jieXiJieGuo.get("score", 0))
                return fenShu, yuanYinLieBiao, jieXiJieGuo

        except Exception:
            # 最后一次还失败就把异常往上抛，让 main.py 去兜底降级。
            # 中间失败就先忍着，再试一次。
            if changShiCiShu == settings.llm_max_retries - 1:
                raise

    # 理论上走不到这儿，除非重试次数配得特别怪
    return 0.0, [], {"skipped": True}


def combine(signals: dict[str, float]) -> float:
    # 加权求和。权重加起来正好是 1，改的时候记得还让它等于 1，
    # 不然总分就不是 0~1 了。
    # 语义占大头 0.35，规则反而最低 0.10，因为规则容易误报。
    quanZhongBiao = {
        "semantic": 0.35,
        "duplicate": 0.20,
        "outlier": 0.20,
        "behavior": 0.15,
        "rule": 0.10,
    }

    zongFen = 0.0
    for luYing in quanZhongBiao:
        # 每路分数先夹到 0~1，防止上游传个 1.5 进来把总分带飞
        fenShu = signals.get(luYing, 0.0)
        fenShu = min(1.0, fenShu)
        fenShu = max(0.0, fenShu)

        quanZhong = quanZhongBiao[luYing]
        zongFen = zongFen + quanZhong * fenShu

    # 再夹一次。浮点运算嘛，偶尔会算出 1.0000000000000002 这种。
    zongFen = min(1.0, zongFen)
    zongFen = max(0.0, zongFen)

    return round(zongFen, 4)


def level_of(score: float) -> str:
    # 分档。0.75 和 0.5 这俩边界是跟产品对过的，别自己调。
    # 注意 0.75 是大于号，0.5 是大于等于号，差一点都不行。
    if score > 0.75:
        return "HIGH"
    if score >= 0.5:
        return "MEDIUM"
    return "LOW"
