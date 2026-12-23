FROM python:3.13-slim

# Install Git, required by dbt dependencies
RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*


WORKDIR /app

# Install dbt dependencies
COPY requirements-dbt.txt .

RUN pip install --no-cache-dir -r requirements-dbt.txt

# Copy the dbt project
COPY dbt_cdebite/ /app/dbt_cdebite/

WORKDIR /app/dbt_cdebite

# Install dbt project packages
RUN dbt deps

# Tell dbt where to find the profile
ENV DBT_PROFILES_DIR=/root/.dbt

# Default command; Airflow will override this
CMD ["dbt", "--version"]