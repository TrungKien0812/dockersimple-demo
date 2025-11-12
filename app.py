import time
import os
import psycopg2
from fastapi import FastAPI

app=FastAPI()

# Lấy thông tin kết nối từ biến môi trường
DB_HOST = os.environ.get('POSTGRES_HOST')
DB_NAME = os.environ.get('POSTGRES_DB')
DB_USER = os.environ.get('POSTGRES_USER')
DB_PASSWORD = os.environ.get('POSTGRES_PASSWORD')

# Biến toàn cục để lưu trữ kết nối DB
db_conn = None

def  connect_db():
    """Thiết lập kết nối tới PostgreSQL và thử lại nếu thất bại/"""
    conn = None
    while conn is None:
        try:
            print("Đang cố gắng kết nối tới PostgreSQL...")
            conn = psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            print("Kết nối thành công!")
        except psycopg2.OperationalError as e:
            print(f"Lỗi kết nối: {e}. Đang đợi 1 giây...")
            time.sleep(1)
    return conn

def initialize_db(conn):
    """Khởi tạo bảng 'visits' nếu nó chưa tồn tại."""
    with conn.cursor() as cur:
        # 1. Tạo bảng
        cur.execute("""
            CREATE TABLE IF NOT EXISTS visits (
                id SERIAL PRIMARY KEY,
                count INTEGER DEFAULT 0
            )
        """)
        # 2. Kiểm tra bản ghi
        cur.execute("SELECT count FROM visits WHERE id = 1")
        if cur.fetchone() is None:
            # 3. Thêm bản ghi đếm ban đầu nếu chưa có
            cur.execute("INSERT INTO visits (id, count) VALUES (1, 0)")
        
        conn.commit()

# Kết nối và khởi tạo Database khi ứng dụng khởi động
# Chúng ta sẽ làm việc này bên ngoài hàm main để đảm bảo kết nối được tạo một lần.
db_conn = connect_db()
initialize_db(db_conn)


@app.get("/")
def read_root():
    """Endpoint chính để tăng và hiển thị số lần truy cập."""
    conn = db_conn
    new_count = 0
    
    with conn.cursor() as cur:
        # Lấy số lần truy cập hiện tại và khóa hàng để cập nhật an toàn
        cur.execute("SELECT count FROM visits WHERE id = 1 FOR UPDATE")
        current_count = cur.fetchone()[0]
        new_count = current_count + 1
        
        # Cập nhật số lần truy cập mới
        cur.execute("UPDATE visits SET count = %s WHERE id = 1", (new_count,))
        conn.commit()
    
    return {
        "message": f"Chào mừng! Bạn đã truy cập trang này {new_count} lần.",
        "source": "Dữ liệu từ PostgreSQL, thông qua FastAPI"
    }

# FastAPI cũng tự động tạo tài liệu API tại /docs (sau khi chạy)