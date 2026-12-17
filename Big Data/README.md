# Big Data Football Streaming Pipeline

A local data-processing pipeline that streams football event CSV data through Apache Kafka, processes it with Apache Spark, and writes summary tables to MySQL.

## Features

- Streams CSV records to the `football_dataset_events` Kafka topic
- Processes Kafka messages with PySpark Structured Streaming or batch reads
- Parses nested incident data
- Calculates match, team, and incident summaries
- Imports summary tables into MySQL
- Includes a NiFi template for workflow orchestration

## Project Structure

```text
Dataset/                      Source CSV files
Kafka/producer_before_nifi.py Kafka producer
Nifi/Finalll_template.xml     NiFi pipeline template
Spark/main_spark_streaming.py Streaming Spark job
Spark/dump.py                 Batch and logging-oriented Spark job
jars/                         Kafka, Spark, and MySQL runtime JARs
spark_offline_download/       Offline Maven dependencies
```

## Requirements

- Java Runtime Environment
- Apache Kafka
- Apache Spark
- Python 3.10 or newer
- PySpark
- `kafka-python`
- Pandas
- MySQL Server
- Optional: Apache NiFi

Install the Python dependencies:

```powershell
python -m pip install pandas kafka-python pyspark
```

Create the MySQL database and update the JDBC credentials and database URL in the Spark scripts before running.

## Run

From the `Big Data` directory:

1. Start Zookeeper and Kafka.
2. Create the producer topic or allow the producer to send to an existing topic.
3. Start the producer:

```powershell
python .\Kafka\producer_before_nifi.py
```

4. Start the Spark job:

```powershell
spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.2.4 `
  --jars .\jars\mysql-connector-java-8.0.33.jar `
  .\Spark\main_spark_streaming.py
```

The exact Spark package and JAR versions may need to match the installed Spark and Java versions.

## Data Notes

The CSV dataset is split across `Dataset/dataset_part_1.csv`, `dataset_part_2.csv`, and `dataset_part_3.csv`. 
Replace placeholder database credentials before using the scripts outside this workspace.
