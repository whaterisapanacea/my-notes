package dao

import (
	"database/sql"
	"fmt"
	"os"
	"path/filepath"

	_ "modernc.org/sqlite"
)

// DB 全局数据库句柄
var DB *sql.DB

// Open 打开 SQLite 数据文件，文件不存在会自动建
func Open(dataDir string) error {
	if err := os.MkdirAll(dataDir, 0755); err != nil {
		return fmt.Errorf("建数据目录失败：%w", err)
	}
	db, err := sql.Open("sqlite", filepath.Join(dataDir, "app.db"))
	if err != nil {
		return err
	}
	if err := db.Ping(); err != nil {
		return err
	}
	DB = db
	return nil
}

// GuanBi 关库
func GuanBi() {
	if DB != nil {
		_ = DB.Close()
	}
}

// YunXingShu 执行建表与初始数据脚本，脚本内容由 main 从嵌入或磁盘读入
func YunXingShu(schemaSQL string, dataSQL string) error {
	if _, err := DB.Exec(schemaSQL); err != nil {
		return fmt.Errorf("建表失败：%w", err)
	}
	if _, err := DB.Exec(dataSQL); err != nil {
		return fmt.Errorf("灌初始数据失败：%w", err)
	}
	return nil
}

// ChaXunYiXing 按条件查总数，where 里用 ? 占位
func ChaXunYiXing(biaoMing string, where string, arg []any) (int, error) {
	sqlStr := "SELECT COUNT(*) FROM " + biaoMing
	if where != "" {
		sqlStr += " WHERE " + where
	}
	var n int
	err := DB.QueryRow(sqlStr, arg...).Scan(&n)
	return n, err
}

// QuanBuChaXun 查全部行，不带分页
func QuanBuChaXun(sqlStr string, arg []any) ([]map[string]any, error) {
	rows, err := DB.Query(sqlStr, arg...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	return huaXian(rows)
}

// FenYeChaXun 带分页的查询，ye 从1开始
func FenYeChaXun(sqlStr string, arg []any, ye, daXiao int) ([]map[string]any, error) {
	if ye < 1 {
		ye = 1
	}
	if daXiao < 1 || daXiao > 100 {
		daXiao = 10
	}
	offset := (ye - 1) * daXiao
	sqlStr = sqlStr + " LIMIT ? OFFSET ?"
	arg = append(arg, daXiao, offset)
	rows, err := DB.Query(sqlStr, arg...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	return huaXian(rows)
}

// huaXian 把结果集转成字典列表，前端好直接用字段名
func huaXian(rows *sql.Rows) ([]map[string]any, error) {
	cols, err := rows.Columns()
	if err != nil {
		return nil, err
	}
	var out []map[string]any
	for rows.Next() {
		vals := make([]any, len(cols))
		ptrs := make([]any, len(cols))
		for i := range vals {
			ptrs[i] = &vals[i]
		}
		if err := rows.Scan(ptrs...); err != nil {
			return nil, err
		}
		row := make(map[string]any, len(cols))
		for i, c := range cols {
			row[c] = vals[i]
		}
		out = append(out, row)
	}
	return out, rows.Err()
}
