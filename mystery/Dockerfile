FROM python:3.12-slim
RUN useradd --create-home arcade
WORKDIR /app
COPY shared/ /app/shared/
COPY harness/ /app/harness/
COPY mystery/requirements.txt /app/mystery/requirements.txt
RUN pip install --no-cache-dir --default-timeout=120 --retries 10 -r /app/mystery/requirements.txt
COPY mystery/ /app/mystery/
WORKDIR /app/mystery
RUN mkdir -p /app/mystery/checkpoints && chown -R arcade /app/mystery/checkpoints
USER arcade
EXPOSE 8301
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8301"]
