FROM python:3.11-slim

RUN apt-get update && apt-get install -y curl iproute2 iputils-ping

WORKDIR /app
COPY load_balancer.py requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "load_balancer.py"]
