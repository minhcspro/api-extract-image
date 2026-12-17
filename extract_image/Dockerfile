# Sử dụng image Python 3.10
FROM python:3.10-slim

# Thiết lập thư mục làm việc
WORKDIR /app

# Copy toàn bộ project vào container
COPY . .

# Cài libGL để hỗ trợ OpenCV
RUN apt-get update && apt-get install -y libgl1 libglib2.0-0

# (Tùy chọn) Nếu bạn cần matplotlib hoặc các gói đồ họa khác:
# RUN apt-get install -y libsm6 libxext6 libxrender-dev

# Cài các Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Hoặc nếu có requirements.txt:
# RUN pip install --no-cache-dir -r requirements.txt

# Chạy ứng dụng FastAPI bằng uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]