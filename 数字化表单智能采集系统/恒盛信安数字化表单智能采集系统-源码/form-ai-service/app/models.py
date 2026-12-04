"""请求和响应用的模型，都是 pydantic 的 BaseModel。

这些字段名是跟 Java 那边一个个对过的，驼峰就驼峰吧，别手贱改成下划线，
一改接口就对不上了。我刚开始还想统一一下命名风格，后来发现牵一发动全身，
算了，能跑就行。
"""
from typing import Any

from pydantic import BaseModel, Field


class FieldDef(BaseModel):
    # 表单里一个字段的定义。key 是字段标识，label 是给人看的标题。
    key: str
    # 默认给空字符串，省得前端没传的时候 None 到处飞
    label: str = ""
    # 字段类型，比如 text、number、radio，检测的时候会看这个
    type: str = ""
    # 选项列表，只有选择题才有，默认给个空列表
    options: list[str] = Field(default_factory=list)
    # 是否必填
    required: bool = False
    # 是否敏感字段，脱敏那块会优先看这个标记
    sensitive: bool = False


class Behavior(BaseModel):
    # 填写行为，前端埋点传上来的。整个对象都可能没有，
    # 所以下面 CheckRequest 里这个字段是可选的。
    startTime: str | None = None
    submitTime: str | None = None
    # 耗时，单位毫秒。这个字段最容易缺，前端有时候算不出来就不传了
    durationMs: int | None = None
    # ip 的哈希，不是明文，别想着从这儿反查出真实 ip
    ipHash: str | None = None
    # 设备指纹的哈希，现在还没咋用上，先留着占个位
    deviceHash: str | None = None


class CheckRequest(BaseModel):
    # 一次检测请求。submissionId 必须有，其他的都能缺。
    submissionId: int
    formId: int | None = None
    formTitle: str = ""
    fields: list[FieldDef] = Field(default_factory=list)
    values: dict[str, Any] = Field(default_factory=dict)
    # 历史提交，拿来查重和算离群值的。没有就空着，逻辑里会判断
    history: list[dict[str, Any]] = Field(default_factory=list)
    behavior: Behavior | None = None


class Reason(BaseModel):
    # 一条检测原因。fieldKey 用 "*" 表示不是某个具体字段的问题
    fieldKey: str
    category: str
    message: str


class CheckResponse(BaseModel):
    # 返回给 Java 那边的结果。这些 key 一个都不能改，人家是按名字取的。
    # 尤其是 submissionId 和 promptVersion，大小写都得一模一样。
    submissionId: int
    score: float = 0.0
    level: str = "LOW"
    status: str = "SUCCESS"
    categories: list[str] = Field(default_factory=list)
    reasons: list[Reason] = Field(default_factory=list)
    signals: dict[str, float] = Field(default_factory=dict)
    model: str = "rule-stat-only"
    promptVersion: str = "v1.0"
    latencyMs: int = 0
    reviewStatus: str = "PENDING"


class HealthResponse(BaseModel):
    # 健康检查的返回，字段少，够用就行
    status: str
    model: str
    configured: bool
    degraded: bool
