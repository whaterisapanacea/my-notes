// 校验规则的默认提示语都放这儿
// 这么整是为了让设计器里加规则的时候不用自己想文案，选完类型自动带一句
// 当然用户还能改，这儿只是给个默认值
export function defaultRuleMessage(leiXing: string, biaoQian: string): string {
  // 这张表就是"规则类型 -> 提示语"的对照表
  // 注意文案别随便动，有些前端测试是照着这个断言的
  const xiaoXiDuiZhao: Record<string, string> = {
    required: `请填写${biaoQian}`,
    length: `${biaoQian}长度不符合要求`,
    numberRange: `${biaoQian}超出允许范围`,
    pattern: `${biaoQian}格式不正确`,
    email: '请输入正确的邮箱',
    phone: '请输入正确的手机号',
    idCard: '请输入正确的身份证号',
    url: '请输入正确的网址',
    postalCode: '请输入正确的邮编',
    dateRange: `${biaoQian}超出日期范围`,
    timeRange: `${biaoQian}超出时间范围`,
    fileType: '文件类型不支持',
    fileSize: '文件过大',
    fileCount: '文件数量不符合要求',
    unique: `${biaoQian}已被使用`,
    compare: `${biaoQian}与其他字段不一致`,
    expression: `${biaoQian}不满足计算条件`,
    asyncRemote: `${biaoQian}未通过远程校验`,
    custom: `${biaoQian}未通过自定义校验`
  }

  // 表里查得到就用查到的，查不到就兜底一句通用的
  // 之前漏了兜底，结果页面上报了个 undefined
  const xiaoXi = xiaoXiDuiZhao[leiXing]
  if (xiaoXi) {
    return xiaoXi
  }
  return `${biaoQian}校验未通过`
}
