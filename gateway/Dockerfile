FROM python:3.12-slim
RUN useradd --create-home arcade
WORKDIR /app
COPY shared/ /app/shared/
COPY harness/ /app/harness/
COPY gateway/requirements.txt /app/gateway/requirements.txt
RUN pip install --no-cache-dir --default-timeout=120 --retries 10 -r /app/gateway/requirements.txt
COPY gateway/ /app/gateway/
WORKDIR /app/gateway
USER arcade
EXPOSE 8300
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8300"]
