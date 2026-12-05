FROM python:3.12-slim
RUN useradd --create-home arcade
WORKDIR /app
COPY shared/ /app/shared/
COPY harness/ /app/harness/
COPY kitchen/requirements.txt /app/kitchen/requirements.txt
RUN pip install --no-cache-dir --default-timeout=120 --retries 10 -r /app/kitchen/requirements.txt
COPY kitchen/ /app/kitchen/
WORKDIR /app/kitchen
USER arcade
EXPOSE 8302
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8302"]
