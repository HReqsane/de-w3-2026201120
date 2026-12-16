import sqlite3

DB_PATH = "dw_kitabxana_2026201120.db"

def search_vulnerable(branch_input: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # TƏHLÜKƏLİ: İstifadəçi girişi birbaşa sətir birləşdirmə (f-string) ilə SQL-ə qatılır
    sql = f"SELECT branch_key, branch_name FROM dim_branch WHERE branch_name = '{branch_input}'"
    print("[VULNERABLE SQL]:", sql)
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return rows

def search_parameterized(branch_input: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # TƏHLÜKƏSİZ: Parametrli sorğu (?) istifadə olunur
    sql = "SELECT branch_key, branch_name FROM dim_branch WHERE branch_name = ?"
    print("[PARAMETERIZED SQL]:", sql, "| param:", repr(branch_input))
    cur.execute(sql, (branch_input,))
    rows = cur.fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    print("=== 1. NORMAL AXTARIŞ ===")
    print("Vulnerable normal:", search_vulnerable("Yasamal"))
    print("Parameterized normal:", search_parameterized("Yasamal"))

    print("\n=== 2. SQL INJECTION HÜCUMU (' OR '1'='1) ===")
    payload = "' OR '1'='1"
    print("Vulnerable injection result (bütün filiallar qaytarıldı!):", search_vulnerable(payload))
    print("Parameterized injection result (heç nə qaytarılmadı, təhlükəsizdir!):", search_parameterized(payload))
