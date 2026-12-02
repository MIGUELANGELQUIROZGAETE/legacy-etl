# DELIBERADAMENTE INSEGURO (ADR-0017): imagen EOL, root, secreto en ENV, sin HEALTHCHECK.
FROM python:3.9
USER root
ENV DB_PASSWORD=Pr0d-ETL-P4ssw0rd!2019
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD python app.py
