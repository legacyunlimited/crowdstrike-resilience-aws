# Resilient AWS Architecture: Preventing Single-Point Failures like the 2024 CrowdStrike Outage

In July 2024, a faulty CrowdStrike Falcon update caused a global Windows outage, grounding airlines and halting operations worldwide.  
This project shows how an AWS-based architecture could have contained the impact through **isolation, immutability, and automated recovery**.

---

## 🧩 Overview

Built with **AWS CDK**, this environment demonstrates:
- Network isolation using **VPC** and subnets across Availability Zones  
- **Application Load Balancer** for fault-tolerant routing  
- **Auto Scaling Group** for self-healing and controlled rollouts  
- **CloudWatch** metrics for visibility and anomaly detection  

---

## 📸 Architecture Snapshots
![VPC Overview](diagrams/vpc_overview.png)
![Load Balancer](diagrams/load_balancer.png)
![Target Group Health](diagrams/target_group_health.png)
![ASG Launch Template](diagrams/asg_details_1.png)
![Scaling Policy](diagrams/asg_details_2.png)
![Monitoring](diagrams/ec2_cpu_utilization.png)
![Application Output](diagrams/hello_page.png)

---

## 🧠 Key Design Principles

| Concept | Description |
|----------|--------------|
| **Blast Radius Control** | Isolates workloads to prevent global impact from one bad update |
| **Immutable Deployments** | Launches new AMIs instead of updating live servers |
| **Automated Rollback** | Unhealthy instances are replaced automatically via ALB health checks |
| **Dependency Isolation** | Each service runs in separate scaling groups and subnets |
| **Observability** | CloudWatch metrics drive proactive scaling and alerts |

---

## 📚 Documentation

- [Full Case Study](docs/case-study.md)  
- [Outage Analysis](docs/outage-analysis.md)  
- [Architecture Design](docs/architecture-design.md)  
- [Implementation Guide](docs/implementation-guide.md)  
- [Failover Test Results](docs/failover-test.md)  
- [Cost Analysis](docs/cost-analysis.md)  
- [Client Takeaways](docs/client-takeaways.md)

---

## 💰 Cost Efficiency
Approx. $30 / month total  
- **t3.micro EC2 instances:** ~$8.50 each  
- **ALB:** ~$18 base  
- **CloudWatch:** ~$2  

> Enterprise-level resilience, startup-level cost.

---

## 🧭 Next Steps
- Add blue/green deployments with GitHub Actions  
- Integrate AWS Fault Injection Simulator for chaos testing  
- Expand to multi-region failover  

---

**Author:** Kendall Boone  
**Date:** October 2025  
**Project:** ComputeStack — Resilient AWS Architecture Case Study

