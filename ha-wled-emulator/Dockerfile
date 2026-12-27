FROM python:3.12-alpine

RUN apk add --no-cache iproute2 iputils-arping
RUN pip install --no-cache-dir aiohttp zeroconf

COPY main.py /main.py
COPY run.sh /run.sh
RUN chmod a+x /run.sh

CMD ["/run.sh"]
