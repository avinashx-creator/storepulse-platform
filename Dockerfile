FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app_v3.py .

ENV PORT=8080
ENV GCP_PROJECT=storepulse-dev
ENV BQ_LOCATION=asia-south1

EXPOSE 8080

CMD ["sh", "-c", "streamlit run app_v3.py --server.address=0.0.0.0 --server.port=${PORT} --server.headless=true"]
