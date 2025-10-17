from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
)
from constructs import Construct

class NetworkStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Free-tier friendly VPC with 1 public subnet (no NAT, no private subnets)
        self.vpc = ec2.Vpc(
            self,
            "ResilientVPC",
            max_azs=2,
            nat_gateways=0,  # 🚫 disables paid NAT
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24,
                )
            ]
        )

