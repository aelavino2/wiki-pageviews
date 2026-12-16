FROM python:3.11-slim-bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends openjdk-17-jre-headless procps curl \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && jupyter labextension disable "@jupyterlab/apputils-extension:announcements"

COPY conf /opt/conf
ENV SPARK_CONF_DIR=/opt/conf PYTHONPATH=/work/src

WORKDIR /work
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--allow-root", "--no-browser", "--ServerApp.token="]
