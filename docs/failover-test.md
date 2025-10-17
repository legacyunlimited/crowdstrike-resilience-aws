# Failover Test
To simulate a CrowdStrike-like failure:
1. Terminated an EC2 instance manually.
2. Observed Auto Scaling Group automatically launch a replacement.
3. Verified ALB routed traffic to the new healthy instance within 60 seconds.

