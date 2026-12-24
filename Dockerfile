FROM python:3.14-alpine

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

CMD ["python","bot.py"] 