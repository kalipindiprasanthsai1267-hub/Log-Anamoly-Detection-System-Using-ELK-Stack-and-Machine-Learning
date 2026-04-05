# Log Anomaly Detection System Using ELK Stack and Machine Learning

![System: ELK Stack](https://img.shields.io/badge/System-ELK_Stack-005571?style=flat-square&logo=elastic)
![Telemetry: Python](https://img.shields.io/badge/Telemetry-Python_3.10-3776AB?style=flat-square&logo=python)
![Inference: Elastic ML](https://img.shields.io/badge/Inference-Unsupervised_ML-F0CF65?style=flat-square)

## Executive Summary
This repository contains the infrastructure configuration, ETL pipeline logic, and machine learning telemetry simulators for a distributed AIOps log anomaly detection system. Designed to monitor microservice environments, the pipeline executes real-time log ingestion, schema-on-write memory type-casting via Grok parsing, and unsupervised stochastic anomaly detection to identify infrastructure degradation without reliance on static thresholding.

## 1. System Architecture
The pipeline utilizes a fully decoupled architecture to ensure high throughput, horizontal scalability, and fault tolerance during network partitioning.

* **Telemetry Generation (`/telemetry_simulator`):** A custom Python daemon generating localized, high-variance infrastructure exhaust (simulating CPU spikes, memory leaks, and network latency).
* **Edge Transport (`Filebeat`):** Lightweight shippers deployed at the edge, tailing dynamic `.log` files and establishing a backpressure-aware TCP connection to the ingestion layer.
* **Stream Processing (`Logstash`):** The centralized ETL engine operating on Port 5044. It utilizes a modular, multi-stage pipeline configuration to normalize incoming JSON/unstructured arrays.
* **Datastore & Inference (`Elasticsearch` & `Kibana`):** A clustered inverted-index datastore (Port 9200) running natively integrated Unsupervised Machine Learning jobs to model baseline distributions and flag real-time deviations.

## 2. ETL Pipeline Topology
The Logstash configuration is chronologically isolated into distinct runtime stages to optimize the execution graph and ensure maintainability.

1. `01-input.conf`: Binds the Beats input plugin, configuring SSL/TLS termination and establishing queue size parameters.
2. `20-parse.conf`: Applies highly optimized Grok regular expressions. Extracts temporal data, severity levels, and specific sub-system states from raw strings.
3. `30-enrich.conf`: Executes memory type-casting (e.g., mutating string-based bytes into integers) and drops malformed or extraneous payload fields to optimize Elasticsearch shard indexing.
4. `40-route.conf`: Applies conditional branching logic to route documents to specific indices based on dynamic variables.
5. `99-output.conf`: Manages the output buffer and connection pooling to the Elasticsearch cluster.

## 3. Mathematical Anomaly Detection Model
Unlike traditional alerting systems that rely on hardcoded thresholds, this system leverages Elastic's Machine Learning nodes to calculate the probability density of metric distributions.

For continuous time-series metrics, the system evaluates localized variance. To identify multivariate anomalies, assuming the telemetry features follow a multivariate Gaussian distribution, the model quantifies the Mahalanobis distance. An event vector $x$ is flagged as anomalous if its distance from the mean vector $\mu$ exceeds the dynamic threshold, normalized by the covariance matrix $\Sigma$ of the feature space:

$$D_M(x) = \sqrt{(x - \mu)^T \Sigma^{-1} (x - \mu)}$$

When the normalized probability of an event bounds drops below a statistically significant threshold (e.g., $P(x) < 0.01$), the system triggers a Change Point Detection event to isolate the specific application sub-domain causing the variance.

## 4. Visual Proof & Telemetry Dashboards

The following operational dashboards validate the pipeline's end-to-end execution and inference accuracy.

### 4.1 ML Node Health & Job Concurrency
Validates the dedicated ML node processing >770,000 documents across concurrent anomaly detection jobs without memory exhaustion or JVM heap crashing.

![ML Node Health](docs/assets/kibana-ml-node-health.jpg)

### 4.2 Time-Series Bounding & Spike Detection
Demonstrates the unsupervised learning bounds (light blue) establishing baseline ingestion rates, successfully trapping and flagging significant volumetric deviations.

![Time Series Anomaly](docs/assets/kibana-time-series-anomaly.jpg)

### 4.3 Log Rate Change Point Analysis
Isolates specific field-value distributions driving a log rate spike, pinpointing the root-cause dimensionality of an anomaly instantly.

![Log Rate Spike](docs/assets/kibana-log-rate-spike.jpg)

### 4.4 Real-time State Aggregation
Custom Kibana Lens visualizations parsing Logstash output to aggregate raw user actions and systemic log counts per application module.

![Custom Visualizations](docs/assets/kibana-custom-visualizations.png)

## 5. Deployment Protocol (VirtualBox Environment)
This system is architected to run natively on an Ubuntu Linux environment provisioned via VirtualBox.

### 5.1 Infrastructure Initialization
The core ELK daemons are managed via `systemctl`. From a cold boot of the Ubuntu virtual machine, execute the following to initialize the datastore and stream processing pipeline:

```bash
# 1. Initialize the Elasticsearch inverted-index and ML nodes
sudo systemctl start elasticsearch
sudo systemctl enable elasticsearch

# 2. Initialize the Kibana web interface
sudo systemctl start kibana
sudo systemctl enable kibana

# 3. Initialize the Logstash ETL pipeline
sudo systemctl start logstash
sudo systemctl enable logstash
```
5.2 Verification
Ensure the network ports are actively listening before generating telemetry:

Elasticsearch: Execute curl -X GET "localhost:9200/"

Logstash Pipeline: Verify TCP port 5044 is open to receive Beats traffic.

Kibana: Navigate to http://localhost:5601 in the browser.

5.3 Telemetry Generation
Once the daemons are active and the ML nodes have stabilized, navigate to the local repository directory to trigger the stochastic load generator:

Bash
cd telemetry_simulator
# Execute the generator in the background
python3 generator.py &
The Unsupervised Machine Learning jobs will require approximately 15 minutes of sustained telemetry ingestion to model the baseline distribution before actively flagging Mahalanobis distance thresholds.
