# Implementation Guide
## Prerequisites
- AWS CLI + CDK installed
- IAM permissions for EC2, ALB, Auto Scaling, CloudWatch

## Steps
1. `cd cdk/`
2. `cdk synth`
3. `cdk deploy`

## Validation
Access the ALB DNS endpoint and confirm load balancing between EC2 instances.

