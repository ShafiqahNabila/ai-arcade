FROM python:3.12-slim
RUN useradd --create-home arcade
WORKDIR /app
COPY shared/ /app/shared/
COPY harness/ /app/harness/
COPY quiz/requirements.txt /app/quiz/requirements.txt
RUN pip install --no-cache-dir --default-timeout=120 --retries 10 -r /app/quiz/requirements.txt
COPY quiz/ /app/quiz/
WORKDIR /app/quiz
USER arcade
EXPOSE 8303
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8303"]
