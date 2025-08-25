import boto3
import pandas as pd
from io import StringIO
import streamlit as st

def get_s3_client():
    """Streamlit secrets를 활용하여 boto3 S3 클라이언트 생성"""
    return boto3.client(
        "s3",
        aws_access_key_id=st.secrets["aws"]["AWS_ACCESS_KEY"],
        aws_secret_access_key=st.secrets["aws"]["AWS_SECRET_ACCESS_KEY"],
        region_name=st.secrets["aws"]["AWS_REGION"]
    )

def load_csv_from_s3(file_key: str) -> pd.DataFrame:
    """S3에서 CSV 파일을 읽어 DataFrame으로 반환"""
    s3 = get_s3_client()
    bucket = st.secrets["aws"]["BUCKET_NAME"]

    response = s3.get_object(Bucket=bucket, Key=file_key)
    status = response.get("ResponseMetadata", {}).get("HTTPStatusCode")
    if status == 200:
        data = response["Body"].read().decode("utf-8")
        return pd.read_csv(StringIO(data))
    else:
        st.error(f"Error fetching file {file_key} (Status: {status})")
        return pd.DataFrame()