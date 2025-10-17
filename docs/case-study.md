# Resilient AWS Architecture: Preventing Single-Point Failures like the 2024 CrowdStrike Outage

## 1. Executive Summary

In mid-2024, a faulty update from CrowdStrike's Falcon sensor caused widespread system failures across Windows machines globally. The outage highlighted a critical lesson: **centralized dependencies without isolation or rollback strategies can cripple operations at scale**.

This project demonstrates how a resilient AWS architecture can **contain blast radius**, **automate recovery**, and **maintain uptime** during similar incidents. Built with AWS CDK, the design uses **immutable infrastructure, automated scaling, and fault-tolerant network segmentation** to minimize risk from cascading failures.

---

## 2. Objective

The goal was to architect an environment that:

* Isolates workloads to prevent a single faulty update from taking down the system.
* Automates scaling, health checks, and failover using AWS-native services.
* Enables instant rollback and recovery through immutable deployments.
* Provides real-time observability to detect and mitigate issues early.

---

## 3. Architecture Overview

The system consists of a **Virtual Private Cloud (VPC)** hosting public subnets with **Application Load Balancer (ALB)** and an **Auto Scaling Group (ASG)** deploying EC2 instances via **Launch Templates**.

Each layer contributes to resilience and fault tolerance:

### **VPC: Network Isolation**

![VPC Overview](vpc_overview.png)
*VPC with public subnets, route tables, and internet gateway — providing network isolation and internet access for the app tier.*

### **Load Balancer: Traffic Distribution & Health Checks**

![Load Balancer](load_balancer.png)
*Application Load Balancer (ALB) distributing incoming traffic across EC2 instances in multiple Availability Zones. Ensures unhealthy instances are automatically bypassed.*

### **Target Group Health: Automated Recovery**

![Target Group Health](target_group_health.png)
*Target Group showing registered EC2 instance in healthy state — confirming end-to-end connectivity and self-healing under load.*

### **Auto Scaling Group: Immutable Deployment Model**

![ASG Details 1](asg_details_1.png)
*Auto Scaling Group linked to launch template for consistent EC2 configuration. Enables controlled rollout and rollback of instance versions.*

### **Scaling Policy: Self-Healing at Scale**

![ASG Policy](asg_details_2.png)
*Target-tracking scaling policy maintaining average CPU utilization at 70%, automatically adding or removing instances based on demand.*

### **EC2 Monitoring: Observability**

![EC2 Monitoring](ec2_cpu_utilization.png)
*CloudWatch metrics visualizing CPU and network utilization — the foundation for predictive scaling and anomaly detection.*

### **Application Output: Service Availability**

![Application Output](hello_page.png)
*Deployed web app accessible through ALB DNS — verifying operational continuity under automated scaling and deployment controls.*

---

## 4. Key Resilience Principles

### **1. Blast Radius Control**

Each component (network, compute, scaling policy) is isolated. A faulty deployment impacts only a single ASG or AZ, not the entire environment.

### **2. Immutable Infrastructure**

No instance modification in place — new AMIs are launched, tested, and promoted. This prevents propagation of bad updates like CrowdStrike’s.

### **3. Automated Rollback**

If new instances fail health checks, ALB removes them automatically, ensuring user traffic remains unaffected.

### **4. Dependency Isolation**

Critical workloads don’t share dependencies. Vendor updates or security agent issues remain contained within their own instances.

### **5. Continuous Observability**

CloudWatch detects abnormal behavior, triggering alerts before cascading failures occur.

---

## 5. How This Design Prevents CrowdStrike-Like Outages

| Failure Mode                       | Preventive Mechanism                                            |
| ---------------------------------- | --------------------------------------------------------------- |
| Faulty agent update across servers | Immutable AMI versioning prevents in-place propagation          |
| Global outage from single image    | Blast-radius control confines failure to one ASG or AZ          |
| Manual rollback delays             | Health checks + ASG termination policies rollback automatically |
| Dependency chain collapse          | Each service runs in isolated subnets and scaling groups        |
| Lack of visibility                 | CloudWatch and ALB health checks provide real-time feedback     |

---

## 6. Deployment Flow

1. CDK synthesizes CloudFormation stack with version-controlled resources.
2. ALB and Target Group distribute traffic only to healthy instances.
3. ASG launches EC2s using immutable AMI and versioned Launch Templates.
4. CloudWatch tracks metrics and triggers scaling or replacement.
5. Failed rollouts are automatically terminated and replaced.

---

## 7. Results

* ✅ **Resilience:** Survives simulated agent or application crashes.
* ✅ **Self-Healing:** ASG replaced unhealthy nodes without manual input.
* ✅ **Controlled Blast Radius:** Isolated test environment absorbed failure without spreading.
* ✅ **High Availability:** ALB continuously routed traffic to healthy targets.

---

## 8. Cost-Efficient Resilience

* **EC2 (t3.micro)** – ~$8.50/month per instance
* **ALB** – ~$18/month base + data processed
* **CloudWatch Metrics** – minimal for standard dashboards

Even at small scale, this architecture demonstrates enterprise-grade fault isolation.

---

## 9. Lessons Learned

* Canary deployments and versioned AMIs are essential safeguards.
* Observability is as critical as redundancy.
* Cloud-native isolation can prevent the next global IT disruption.

---

## 10. Next Steps

* Add blue/green and canary deployment pipelines.
* Integrate AWS Fault Injection Simulator for chaos testing.
* Expand to multi-region failover architecture.

---

**Author:** Kendall Boone
**Date:** October 2025
**Project:** ComputeStack — Resilient AWS Architecture Case Study

