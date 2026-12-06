FROM python:3.12.16
RUN apt-get update && apt-get install -y --no-install-recommends less && rm -rf /var/lib/apt/lists/*
RUN git clone https://github.com/pallets/click.git /app && git -C /app checkout --detach 8b19813f2bfca99f1018a587a8cf54fc959f2e5d
WORKDIR /app
RUN pip install pytest==9.2.0 -e .
COPY . /tests/
