"""FastAPI 的入口，就俩接口：健康检查、内部检测。

说个我踩过的坑：AI 检测这东西只能当参考，绝对不能拿来卡用户提交。
所以你看下面，不管检测里出啥幺蛾子，最后都会兜成一个降级结果返回。
宁可少查一次，也不能让表单提交失败，这是底线。
"""
from __future__ import annotations

import time
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import ValidationError

from . import detectors
from .config import settings
from .models import CheckRequest, CheckResponse, HealthResponse, Reason

# 应用实例。title 和 version 会在 /docs 页面上显示，别乱改。
app = FastAPI(title="恒盛信安 AI 异常识别服务", version="1.0.0")


@app.get("/ai/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    # 判断大模型到底配没配。key 和地址两个都得有，少一个都算没配。
    # 我一开始只判断了 key，结果地址空着也返回 OK，
    # 联调的时候被同学问了一回，从那以后就老老实实两个都看了。
    yiPeiZhi = False
    if settings.llm_api_key:
        if settings.llm_base_url:
            yiPeiZhi = True

    # 先按"配好了"填默认值，没配再改，省得写两遍 return
    zhuangTai = "OK"
    moXingMing = settings.llm_model
    if not yiPeiZhi:
        zhuangTai = "DEGRADED"
        moXingMing = "rule-stat-only"

    return HealthResponse(
        status=zhuangTai,
        model=moXingMing,
        configured=yiPeiZhi,
        degraded=not yiPeiZhi,
    )


@app.post("/internal/ai/check", response_model=CheckResponse)
async def check(payload: CheckRequest, x_internal_token: str | None = Header(default=None)) -> CheckResponse:
    # 内部接口，先验令牌。没有令牌或者对不上，一律 403。
    # 这个 detail 文案别改，前端有人按这个字符串判断过。
    if not x_internal_token or x_internal_token != settings.ai_internal_token:
        raise HTTPException(status_code=403, detail="invalid internal token")

    # 记个开始时间，最后算耗时用
    kaiShiShiJian = time.monotonic()

    try:
        # 正常路径。耗时提示值在这里现算，_check 里会保证至少是 1
        return await _check(payload, int((time.monotonic() - kaiShiShiJian) * 1000))
    except Exception as cuoWu:
        # 兜底。模型超时、返回的 JSON 解析不了、网络断了，全走这里。
        # cuoWu 现在既没往外抛也没打印，留着是为了以后排查方便，
        # 真要查问题的时候在这儿加一行 print 就行。
        zuiZhongHaoShi = int((time.monotonic() - kaiShiShiJian) * 1000)
        jiangJiJieGuo = CheckResponse(
            submissionId=payload.submissionId,
            status="DEGRADED",
            score=0.0,
            level="LOW",
            categories=[],
            reasons=[],
            model="rule-stat-only",
            promptVersion=settings.prompt_version,
            latencyMs=zuiZhongHaoShi,
            signals={
                "semantic": 0.0,
                "duplicate": 0.0,
                "outlier": 0.0,
                "behavior": 0.0,
                "rule": 0.0,
            },
        )
        return jiangJiJieGuo


async def _check(payload: CheckRequest, latency_hint: int) -> CheckResponse:
    # 五路检测一路一路跑，顺序别换。L1 规则最便宜，放最前面；
    # 语义那个要调外部接口，放最后，挂了也不影响前面几路。
    guiZeFen, guiZeYuanYin = detectors.l1_rules(payload)
    chongFuFen, chongFuYuanYin = detectors.l2_duplicate(payload)
    liQunFen, liQunYuanYin = detectors.l2_outlier(payload)
    xingWeiFen, xingWeiYuanYin = detectors.l2_behavior(payload)
    yuYiFen, yuYiYuanYin, yuYiFuJia = await detectors.l3_semantic(payload)

    # 把五路的理由合并成一个大列表。这里没用列表相加，
    # 是因为还要顺手收集分类，分开写虽然啰嗦点，但一眼能看明白在干啥。
    quanBuYuanYin: list[Reason] = []
    fenLeiJi: set[str] = set()

    jiGeYuanYinZu = (guiZeYuanYin, chongFuYuanYin, liQunYuanYin, xingWeiYuanYin, yuYiYuanYin)
    for yiZuYuanYin in jiGeYuanYinZu:
        for yiGeYuanYin in yiZuYuanYin:
            quanBuYuanYin.append(yiGeYuanYin)
            fenLeiJi.add(yiGeYuanYin.category)

    # signals 的 key 是给前端画图用的，名字不能改
    xinHaoBiao = {
        "semanticScore": round(yuYiFen, 4),
        "duplicateScore": round(chongFuFen, 4),
        "outlierScore": round(liQunFen, 4),
        "behaviorScore": round(xingWeiFen, 4),
        "ruleHitScore": round(guiZeFen, 4),
    }

    # 加权总分。combine 里自己会再夹一次 0~1，这里不用管
    geLuFenShu = {
        "semantic": yuYiFen,
        "duplicate": chongFuFen,
        "outlier": liQunFen,
        "behavior": xingWeiFen,
        "rule": guiZeFen,
    }
    zongFen = detectors.combine(geLuFenShu)

    # 语义那路被跳过（没配 key）就算降级。注意只认 skipped 这个标记，
    # 别自己瞎猜，detectors 里返回啥就是啥。
    shiJiangJi = bool(yuYiFuJia.get("skipped"))

    # 降级的时候模型名要写成 rule-stat-only，
    # 不然前端会以为真的调了模型，对账的时候对不上。
    moXingMing = settings.llm_model
    zhuangTai = "SUCCESS"
    if shiJiangJi:
        moXingMing = "rule-stat-only"
        zhuangTai = "DEGRADED"

    # latencyMs 至少给 1。0 看着像没测，其实只是跑得太快了。
    haoShi = latency_hint
    if haoShi < 1:
        haoShi = 1

    return CheckResponse(
        submissionId=payload.submissionId,
        score=zongFen,
        level=detectors.level_of(zongFen),
        status=zhuangTai,
        categories=sorted(fenLeiJi),
        reasons=quanBuYuanYin,
        signals=xinHaoBiao,
        model=moXingMing,
        promptVersion=settings.prompt_version,
        latencyMs=haoShi,
    )
