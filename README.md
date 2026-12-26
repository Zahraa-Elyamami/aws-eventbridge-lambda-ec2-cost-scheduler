# AWS FinOps Automation: Tag-Based EC2 Cost Scheduler (EventBridge, Lambda & SNS)

## Architecture Diagram
![EC2 FinOps Cost Scheduler Architecture](0-ec2-finops-scheduler-architecture.jpg)

## Overview
Non-production compute instances left running overnight and on weekends represent one of the most common sources of wasted cloud spend. This project implements a serverless FinOps automation pipeline in `us-west-2` (Oregon) using **Amazon EventBridge**, **AWS Lambda (Python 3.12 / Boto3)**, and **Amazon SNS** to automatically stop running `Dev` EC2 instances on a recurring schedule while leaving `Prod` workloads completely untouched.

---

## Architecture & Safety Controls
* **Tag-Based Blast-Radius Isolation:** Uses `ec2.describe_instances` server-side filtering (`tag:Environment=Dev` AND `instance-state-name=running`) inside [`lambda_function.py`](lambda_function.py) so production servers (`Environment=Prod`) are strictly excluded from shutdown actions.
* **Decoupled Configuration:** Passes the target SNS Topic ARN dynamically via Lambda Environment Variables (`SNS_TOPIC_ARN`) rather than hardcoding AWS Account IDs in source code.
* **Event-Driven Scheduling:** Triggered automatically via an **Amazon EventBridge** schedule rule (tested live with `rate(5 minutes)`; deployed in production using `cron(0 2 * * ? *)` for nightly 6:00 PM PST off-hours shutdown).
* **Audit Logging & Reporting:** Records every execution summary to **Amazon CloudWatch Logs** and delivers an automated status email via **Amazon SNS**.

---

## Verification & Live Execution Proof

### 1. Tag-Isolated Instance Shutdown (`Dev` Stopped vs. `Prod` Running)
Verified that both `dev-app-server` instances transitioned to `Stopped` while `prod-critical-server` remained `Running`:

![EC2 Dev Stopped Prod Running](1-ec2-dev-stopped-prod-running.png)

### 2. EventBridge Trigger & CloudWatch Execution Logs
Verified scheduled EventBridge invocation and `boto3` execution trace inside CloudWatch Logs:

![Lambda EventBridge and CloudWatch Logs](2-lambda-eventbridge-logs.png)

### 3. Automated SNS FinOps Email Summary
Verified automated email delivery listing the exact stopped `Dev` Instance IDs:

![SNS FinOps Email Report](3-sns-finops-email.png)
