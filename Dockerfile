FROM python:3.12-alpine
WORKDIR /app
COPY chessportable/ /app/chessportable/
ENV PYTHONPATH=/app
ENTRYPOINT ["python3", "-m", "chessportable"]
