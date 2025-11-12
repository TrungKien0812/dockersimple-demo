# Sử dụng base image Python chính thức
FROM python:3.9-slim

# Thiết lập thư mục làm việc trong container
WORKDIR /usr/src/app

# Sao chép file yêu cầu và cài đặt dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Sao chép mã nguồn ứng dụng
COPY app.py ./

# Lệnh mặc định để chạy ứng dụng (sử dụng uvicorn)
# --host 0.0.0.0 là bắt buộc để container có thể truy cập được từ bên ngoài
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "80"]