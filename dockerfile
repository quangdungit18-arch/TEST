# Sử dụng Base Image (Nền tảng)
# Chọn phiên bản python:3.10-slim-buster: 
# - '3.10' là phiên bản Python ổn định.
# - 'slim-buster' là phiên bản Linux Debian tối giản, giúp Image NHẸ và NHANH.
FROM python:3.10-slim-buster

# Thiết lập biến môi trường quan trọng
# PYTHONUNBUFFERED=1 đảm bảo output (log) từ Python được đẩy ra ngay lập tức, 
# rất quan trọng cho việc giám sát (O1) trong môi trường container.
ENV PYTHONUNBUFFERED 1

# Thiết lập thư mục làm việc bên trong Container
WORKDIR /app

# (Bước 2.3) Sao chép file dependencies và cài đặt (Tận dụng Caching)
# Sao chép requirements.txt vào thư mục /app
COPY requirements.txt .

# (Bước 2.4) Cài đặt các thư viện
# --no-cache-dir: Không lưu trữ cache gói cài đặt, giúp giảm kích thước Image.
# Cài đặt các dependencies cần thiết cho pandas và pyarrow
RUN apt-get update && apt-get install -y \
    build-essential \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

# (Bước 2.5) Sao chép toàn bộ mã nguồn
# Sao chép tất cả file trong thư mục hiện tại của Host (bao gồm etl_script.py) vào /app trong Container
COPY . .

# (Bước 2.6) Lệnh Mặc Định để Chạy Container
# CMD định nghĩa lệnh được thực thi khi Container khởi động.
# Đây là cách chúng ta chạy ETL script.
# Lưu ý: Các tham số như S3_BUCKET_NAME sẽ được truyền qua lệnh 'docker run -e ...'
CMD ["python", "etl_script.py"]