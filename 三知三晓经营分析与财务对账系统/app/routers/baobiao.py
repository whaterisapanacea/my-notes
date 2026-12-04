import csv
import io
from urllib.parse import quote

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from app import db

router = APIRouter(prefix="/baobiao")

# 支持的报表类型和对应的取数逻辑
BAOBIAO_LEI_XING = {
    "ying_shou": "营收明细表",
    "ke_xiao": "课消统计表",
    "zhifu": "支付流水表",
    "dingdan": "订单流水表",
    "chae": "差额核对表",
}


@router.get("/leixing")
def lei_xing_lie_biao():
    return [{"bian_hao": k, "ming_cheng": v}
            for k, v in BAOBIAO_LEI_XING.items()]


def _xiaoqu_name(conn, xiaoqu_id):
    if not xiaoqu_id:
        return ""
    row = conn.execute(
        "SELECT ming_cheng FROM xiaoqu WHERE id = ?", (xiaoqu_id,)
    ).fetchone()
    return row["ming_cheng"] if row else ""


def _kecheng_name(conn, kecheng_id):
    if not kecheng_id:
        return ""
    row = conn.execute(
        "SELECT ming_cheng FROM kecheng WHERE id = ?", (kecheng_id,)
    ).fetchone()
    return row["ming_cheng"] if row else ""


@router.get("/jilu")
def dao_chu_ji_lu(request: Request, ye: int = 1, da_xiao: int = 10):
    # 导出记录列表：每次成功导出 CSV 都会留一条
    conn = db.get_conn()
    try:
        zong = conn.execute(
            "SELECT COUNT(*) AS n FROM baobiao_daochu"
        ).fetchone()["n"]
        kai_shi = (ye - 1) * da_xiao
        rows = conn.execute(
            "SELECT * FROM baobiao_daochu "
            "ORDER BY id DESC LIMIT ? OFFSET ?",
            (da_xiao, kai_shi),
        ).fetchall()
        return {"lie_biao": [dict(r) for r in rows],
                "zong": zong, "ye": ye, "da_xiao": da_xiao}
    finally:
        conn.close()


@router.get("/daochu")
def dao_chu(request: Request, baobiao_lei_xing: str = "",
            kaishi: str = "", jieshu: str = "", xiaoqu_id: int = 0):
    if baobiao_lei_xing not in BAOBIAO_LEI_XING:
        return {"ok": False, "msg": "报表类型不对"}
    conn = db.get_conn()
    try:
        header = []
        rows = []
        if baobiao_lei_xing == "ying_shou":
            header = ["日期", "校区", "营收额", "订单数"]
            tiaojian = " WHERE 1=1"
            canshu = []
            if kaishi:
                tiaojian += " AND zhou_qi >= ?"
                canshu.append(kaishi)
            if jieshu:
                tiaojian += " AND zhou_qi <= ?"
                canshu.append(jieshu)
            raw = conn.execute(
                "SELECT zhou_qi, xiaoqu_id, zhi_zhi, shu_liang "
                "FROM (SELECT * FROM kanban_data" + tiaojian + ") "
                "ORDER BY zhou_qi",
                canshu,
            ).fetchall()
            rows = [[r["zhou_qi"], _xiaoqu_name(conn, r["xiaoqu_id"]),
                     r["zhi_zhi"], r["shu_liang"]] for r in raw]
        elif baobiao_lei_xing == "ke_xiao":
            header = ["日期", "校区", "课程", "课消金额", "课消课时"]
            tiaojian = " WHERE 1=1"
            canshu = []
            if kaishi:
                tiaojian += " AND zhou_qi >= ?"
                canshu.append(kaishi)
            if jieshu:
                tiaojian += " AND zhou_qi <= ?"
                canshu.append(jieshu)
            raw = conn.execute(
                "SELECT zhou_qi, xiaoqu_id, kecheng_id, zhi_zhi, "
                "shu_liang FROM (SELECT * FROM kanban_data"
                + tiaojian + ") ORDER BY zhou_qi",
                canshu,
            ).fetchall()
            rows = [[r["zhou_qi"], _xiaoqu_name(conn, r["xiaoqu_id"]),
                     _kecheng_name(conn, r["kecheng_id"]),
                     r["zhi_zhi"], r["shu_liang"]] for r in raw]
        elif baobiao_lei_xing == "zhifu":
            header = ["流水号", "订单号", "支付方式", "金额", "支付时间"]
            tiaojian = " WHERE 1=1"
            canshu = []
            if kaishi:
                tiaojian += " AND zhifu_shijian >= ?"
                canshu.append(kaishi)
            if jieshu:
                tiaojian += " AND zhifu_shijian <= ?"
                canshu.append(jieshu)
            raw = conn.execute(
                "SELECT liushui_hao, dingdan_id, zhifu_fangshi, "
                "jin_e, zhifu_shijian FROM (SELECT * FROM zhifu_liushui"
                + tiaojian + ") ORDER BY zhifu_shijian",
                canshu,
            ).fetchall()
            rows = []
            for r in raw:
                dingdan_hao = ""
                if r["dingdan_id"]:
                    h = conn.execute(
                        "SELECT dingdan_hao FROM dingdan WHERE id = ?",
                        (r["dingdan_id"],),
                    ).fetchone()
                    if h:
                        dingdan_hao = h["dingdan_hao"]
                rows.append([r["liushui_hao"], dingdan_hao,
                             r["zhifu_fangshi"], r["jin_e"],
                             r["zhifu_shijian"]])
        elif baobiao_lei_xing == "dingdan":
            header = ["订单号", "学员", "校区", "课程", "金额", "下单时间"]
            tiaojian = " WHERE 1=1"
            canshu = []
            if kaishi:
                tiaojian += " AND xiaDan_shijian >= ?"
                canshu.append(kaishi)
            if jieshu:
                tiaojian += " AND xiaDan_shijian <= ?"
                canshu.append(jieshu)
            if xiaoqu_id:
                tiaojian += " AND xiaoqu_id = ?"
                canshu.append(xiaoqu_id)
            raw = conn.execute(
                "SELECT d.dingdan_hao, d.xueyuan, d.xiaoqu_id, "
                "d.kecheng_id, d.jin_e, d.xiaDan_shijian "
                "FROM (SELECT * FROM dingdan" + tiaojian + ") "
                "ORDER BY xiaDan_shijian",
                canshu,
            ).fetchall()
            rows = [[r["dingdan_hao"], r["xueyuan"],
                     _xiaoqu_name(conn, r["xiaoqu_id"]),
                     _kecheng_name(conn, r["kecheng_id"]),
                     r["jin_e"], r["xiaDan_shijian"]] for r in raw]
        else:
            header = ["核对号", "订单号", "实收", "课消", "差额", "状态"]
            tiaojian = " WHERE 1=1"
            canshu = []
            if kaishi:
                tiaojian += " AND he_xiao_ri_qi >= ?"
                canshu.append(kaishi)
            if jieshu:
                tiaojian += " AND he_xiao_ri_qi <= ?"
                canshu.append(jieshu)
            neibu = ("SELECT c.*, d.dingdan_hao FROM cha_e c "
                     "LEFT JOIN dingdan d ON c.dingdan_id = d.id")
            raw = conn.execute(
                "SELECT cha_e_hao, dingdan_hao, shi_shou, ke_xiao, "
                "cha_e, zhuang_tai FROM (" + neibu + tiaojian + ")",
                canshu,
            ).fetchall()
            rows = [list(r) for r in raw]

        # 拼 CSV，Excel 直接能打开
        buf = io.StringIO()
        buf.write("\ufeff")
        writer = csv.writer(buf)
        writer.writerow(header)
        for row in rows:
            writer.writerow(row)
        wen_jian_ming = BAOBIAO_LEI_XING[baobiao_lei_xing] + \
            "_" + (kaishi or "all") + ".csv"
        # 记一条导出记录
        conn.execute(
            "INSERT INTO baobiao_daochu (baobiao_lei_xing, "
            "dao_chu_shijian, shui_jian_fan_wei, xiaoqu_id, "
            "wen_jian_ming, zhuang_tai) VALUES (?,?,?,?,?,?)",
            (BAOBIAO_LEI_XING[baobiao_lei_xing],
             __import__("datetime").date.today().strftime("%Y-%m-%d"),
             kaishi + "~" + jieshu if kaishi and jieshu else "",
             0, wen_jian_ming, "已导出"),
        )
        conn.commit()
        return StreamingResponse(
            iter([buf.getvalue().encode("utf-8")]),
            media_type="text/csv",
            headers={"Content-Disposition":
                     "attachment; filename*=UTF-8\x27\x27" + quote(wen_jian_ming)},
        )
    finally:
        conn.close()
