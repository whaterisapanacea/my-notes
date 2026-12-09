# 全系统共用的文案与白名单，改起来只动这一处

ROLE_NAMES = ("管理员", "审核员", "普通会员")

HUODONG_STATUS = ("草稿", "已发布", "进行中", "已结束", "已取消")

BAOMING_STATUS = ("待审核", "通过", "驳回", "作废")

QIANDAO_STATUS = ("未签到", "已签到", "已作废")

FUJIAN_TYPES = ("PDF文档", "Word文档", "Excel表格", "图片", "文本文件")

TONGZHI_TARGET = ("全部会员", "指定活动")

MOBAN_TYPES = ("单行文本", "多行文本", "手机号", "邮箱", "数字", "单选")

SIAN_YI_FAN_WEI = ("全部活动",)

SIGNIN_METHODS = ("现场登记", "核验签到", "批量核验")

PAGE_DEFAULT = 10
PAGE_MAX = 200

UPLOAD_MAX_MB = 20

# 附件类型到扩展名的映射，下载时按它找文件
FUJIAN_SUFFIX = {
    "PDF文档": ".pdf",
    "Word文档": ".docx",
    "Excel表格": ".xlsx",
    "图片": ".png",
    "文本文件": ".txt",
}

# 空列表的兜底文案
EMPTY_TIPS = {
    "huodong": "还没有活动，去活动管理里新建一场",
    "baoming": "这个活动还没有人报名",
    "canhui": "参会台账还是空的，审核通过的报名会自动进来",
    "fujian": "活动还没有附件，上传议程和材料方便会员查看",
    "tongzhi": "还没有发过通知",
    "yonghu": "账号列表是空的",
    "fenlei": "分类还没配置，先加几个分类",
    "moban": "还没有表单模板，配一个默认模板再建活动",
}
