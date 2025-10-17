#!/usr/bin/env python3
import aws_cdk as cdk

# Import your custom stacks
from network_stack import NetworkStack
from compute_stack import ComputeStack
from monitoring_stack import MonitoringStack
from security_stack import SecurityStack

app = cdk.App()

# 🧱 1. Create the networking layer
network_stack = NetworkStack(app, "NetworkStack")

# ⚙️ 2. Create the compute layer (depends on the VPC)
compute_stack = ComputeStack(app, "ComputeStack", vpc=network_stack.vpc)

# ️ 3. Add monitoring (CloudWatch, alarms, etc.)
monitoring_stack = MonitoringStack(app, "MonitoringStack", vpc=network_stack.vpc)

#  4. Add security components (IAM, GuardDuty, etc.)
security_stack = SecurityStack(app, "SecurityStack", vpc=network_stack.vpc)

#  Optional: cross-stack dependencies
monitoring_stack.add_dependency(compute_stack)
security_stack.add_dependency(network_stack)

#  Synthesize CloudFormation templates
app.synth()

