from aws_cdk import (
    Stack,
    aws_iam as iam,
    aws_guardduty as guardduty,
    aws_ssm as ssm,
)
from constructs import Construct


class SecurityStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 👤 Create an IAM role for EC2 instances
        self.instance_role = iam.Role(
            self,
            "EC2InstanceRole",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            description="Role allowing EC2 instances to access SSM and CloudWatch",
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("AmazonSSMManagedInstanceCore"),
                iam.ManagedPolicy.from_aws_managed_policy_name("CloudWatchAgentServerPolicy")
            ]
        )

        # 🛡️ Enable GuardDuty for the account (detects anomalies)
        guardduty.CfnDetector(self, "GuardDutyDetector", enable=True)

        # ⚙️ Create a sample SSM Automation Document
        # This could simulate rollback or patch mitigation logic
        ssm.CfnDocument(
            self,
            "RollbackAgentAutomation",
            document_type="Automation",
            content={
                "schemaVersion": "0.3",
                "description": "Simulated rollback of a faulty agent update",
                "mainSteps": [
                    {
                        "action": "aws:runCommand",
                        "name": "RollbackCrowdStrikeAgent",
                        "inputs": {
                            "DocumentName": "AWS-RunShellScript",
                            "Parameters": {
                                "commands": [
                                    "echo 'Simulating rollback of agent configuration...'",
                                    "sleep 5",
                                    "echo 'Rollback completed successfully.'"
                                ]
                            }
                        }
                    }
                ]
            }
        )

