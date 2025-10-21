import logging
import os
import sys
import json
from datetime import datetime

# Giả định thư viện được dùng: requests (tải), pandas (xử lý), và boto3 (S3)
# import requests 
# import pandas as pd 
# import boto3 

# =========================================================================
# 1. KHU VỰC CẤU HÌNH & HẰNG SỐ (CONFIGURATION & CONSTANTS)
# =========================================================================

# Khai báo các biến môi trường
SHAREPOINT_LIST_API = os.environ.get("SHAREPOINT_API_ENDPOINT")
S3_BUCKET_NAME = os.environ.get("S3_TARGET_BUCKET")
REGION_NAME = "ap-southeast-1" # Ví dụ: Singapore/Việt Nam
OUTPUT_FILE_FORMAT = "parquet" # hoặc "json"

# Cấu hình Logging
LOG_FILE = f"etl_job_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

# =========================================================================
# 2. KHU VỰC HÀM (FUNCTIONS)
# =========================================================================

def extract_data(api_url):
    """
    [E] - Tải dữ liệu thô từ SharePoint List API.
    Sử dụng Exception Handling để xử lý lỗi mạng.
    """
    logging.info(f"Bắt đầu trích xuất dữ liệu từ: {api_url}")
    if not api_url:
        raise ValueError("SHAREPOINT_API_ENDPOINT chưa được định nghĩa.")

    try:
        # Giả lập kết nối API và lấy dữ liệu JSON
        # response = requests.get(api_url, timeout=30)
        # response.raise_for_status() # Bắt các lỗi HTTP (4xx hoặc 5xx)
        # raw_data = response.json().get('d', {}).get('results', [])
        
        # Dữ liệu giả định
        raw_data = [{'ID': 1, 'Title': 'Item A', 'Value': 100}, 
                    {'ID': 2, 'Title': 'Item B', 'Value': 200, 'Raw': '{"extra": "info"}'}]
        
        logging.info(f"Trích xuất thành công {len(raw_data)} bản ghi.")
        return raw_data
    except Exception as e:
        # [R1] Xử lý ngoại lệ
        logging.error(f"LỖI TRÍCH XUẤT: Không thể kết nối hoặc tải dữ liệu. Chi tiết: {e}")
        raise # Tái raise để Main Block có thể bắt và kết thúc job.


def transform_data(raw_data):
    """
    [T] - Xử lý dữ liệu thô, làm sạch và chuyển đổi thành DataFrame.
    """
    logging.info("Bắt đầu chuyển đổi dữ liệu...")
    if not raw_data:
        logging.warning("Dữ liệu thô rỗng, bỏ qua bước chuyển đổi.")
        # Giả lập DataFrame rỗng
        return []

    try:
        # Chuyển List of Dicts sang DataFrame (giả định dùng Pandas)
        # df = pd.DataFrame(raw_data)
        
        # Áp dụng logic xử lý (ví dụ: làm sạch cột, chuyển đổi kiểu dữ liệu)
        # df['processed_time'] = datetime.now()
        
        # Giả lập dữ liệu đã xử lý
        processed_data = [{'id': item['ID'], 'label': item['Title'], 'timestamp': datetime.now().isoformat()} for item in raw_data]

        logging.info("Chuyển đổi dữ liệu thành công.")
        return processed_data
    except Exception as e:
        logging.error(f"LỖI CHUYỂN ĐỔI: Thao tác Pandas thất bại. Chi tiết: {e}")
        raise


def load_data_to_s3(data, bucket_name, file_format):
    """
    [L] - Đóng gói dữ liệu (JSON/Parquet) và tải lên S3.
    """
    logging.info(f"Bắt đầu tải dữ liệu lên S3 ({bucket_name}). Định dạng: {file_format}")
    
    if not data:
        logging.info("Dữ liệu sau khi xử lý rỗng, không tải lên S3.")
        return

    # Tạo đường dẫn S3 theo cấu trúc năm/tháng/ngày (ví dụ cho Catalog/Partition)
    s3_key_path = datetime.now().strftime("data/%Y/%m/%d/")
    s3_filename = f"etl_data_{datetime.now().strftime('%H%M%S')}.{file_format}"
    
    # Giả lập kết nối S3
    # s3_client = boto3.client('s3', region_name=REGION_NAME)

    try:
        # Giả định: Lưu vào file tạm thời (hoặc buffer)
        if file_format == "json":
             # Tải lên S3 bằng đối tượng (bytes)
             # s3_client.put_object(
             #     Bucket=bucket_name,
             #     Key=s3_key_path + s3_filename,
             #     Body=json.dumps(data).encode('utf-8')
             # )
             pass # Giả lập thành công

        elif file_format == "parquet":
            # df.to_parquet('temp.parquet')
            # s3_client.upload_file('temp.parquet', bucket_name, s3_key_path + s3_filename)
            pass # Giả lập thành công

        logging.info(f"Tải lên S3 thành công. Địa chỉ: s3://{bucket_name}/{s3_key_path}{s3_filename}")
    except Exception as e:
        logging.error(f"LỖI LOAD DỮ LIỆU S3: Không thể kết nối hoặc tải file lên. Chi tiết: {e}")
        raise


# =========================================================================
# 3. KHU VỰC THỰC THI CHÍNH (MAIN EXECUTION BLOCK)
# =========================================================================

if __name__ == "__main__":
    try:
        logging.info("--- BẮT ĐẦU ETL JOB ---")

        # 1. Extract
        extracted_data = extract_data(SHAREPOINT_LIST_API)
        
        # 2. Transform
        transformed_data = transform_data(extracted_data)
        
        # 3. Load
        load_data_to_s3(transformed_data, S3_BUCKET_NAME, OUTPUT_FILE_FORMAT)

        logging.info("--- ETL JOB HOÀN TẤT THÀNH CÔNG ---")
        sys.exit(0) # [O3] Mã thoát thành công

    except Exception as main_error:
        # Bắt lỗi từ bất kỳ bước nào trong Extract/Transform/Load
        logging.critical(f"JOB THẤT BẠI HOÀN TOÀN. Chi tiết lỗi cuối cùng: {main_error}")
        sys.exit(1) # [O3] Mã thoát thất bại