from aws_cdk import (
    Stack,
    Duration,
    aws_cloudwatch as cloudwatch,
    aws_cloudwatch_actions as cw_actions,
    aws_sns as sns,
    aws_sns_subscriptions as subs,
    aws_events as events,
    aws_events_targets as targets,
    aws_logs as logs,
    aws_lambda as _lambda,
    aws_iam as iam,
)
from constructs import Construct


class MonitoringStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 📢 SNS topic for alerts
        alert_topic = sns.Topic(
            self,
            "ResilienceAlertTopic",
            display_name="CrowdStrikeResilienceAlerts"
        )

        # Example email subscriber (replace with your real email)
        alert_topic.add_subscription(
            subs.EmailSubscription("youremail@example.com")
        )

        # 🔍 CloudWatch alarm (monitors EC2 instance health)
        alarm = cloudwatch.Alarm(
            self,
            "InstanceHealthAlarm",
            metric=cloudwatch.Metric(
                namespace="AWS/EC2",
                metric_name="StatusCheckFailed",
                statistic="Average",
                period=Duration.minutes(5)
            ),
            threshold=1,
            evaluation_periods=1,
            comparison_operator=cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
            alarm_description="Triggers if EC2 instance health check fails.",
            treat_missing_data=cloudwatch.TreatMissingData.NOT_BREACHING
        )

        # 🧠 Send notifications to SNS
        alarm.add_alarm_action(cw_actions.SnsAction(alert_topic))

        # 🧾 Lambda that will trigger SSM Automation
        rollback_lambda = _lambda.Function(
            self,
            "TriggerRollbackLambda",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="index.handler",
            code=_lambda.Code.from_inline(
                """
import boto3, os

def handler(event, context):
    ssm = boto3.client('ssm')
    instance_id = os.environ.get('INSTANCE_ID', 'i-0123456789abcdef0')
    try:
        response = ssm.start_automation_execution(
            DocumentName='RollbackAgentAutomation',
            Parameters={'InstanceId': [instance_id]}
        )
        print('Started rollback automation:', response)
    except Exception as e:
        print('Error starting automation:', e)
    return {'status': 'ok'}
"""
            ),
            environment={
                "INSTANCE_ID": "i-0123456789abcdef0"  # ✅ Replace with a real or test instance ID
            },
            timeout=Duration.seconds(30),
        )

        # Grant Lambda permission to trigger SSM automation
        rollback_lambda.add_to_role_policy(
            iam.PolicyStatement(
                actions=["ssm:StartAutomationExecution"],
                resources=["*"]
            )
        )

        # 🔄 EventBridge rule: trigger Lambda on alarm
        rollback_rule = events.Rule(
            self,
            "TriggerRollbackRunbook",
            description="Automatically triggers SSM rollback Lambda when EC2 alarm goes ALARM",
            event_pattern=events.EventPattern(
                source=["aws.cloudwatch"],
                detail_type=["CloudWatch Alarm State Change"],
                detail={"state": {"value": ["ALARM"]}},
            ),
        )

        # ⚙️ Target = Lambda (starts SSM Automation)
        rollback_rule.add_target(targets.LambdaFunction(rollback_lambda))

        # 🪵 Optional CloudWatch log group for debugging
        logs.LogGroup(self, "RollbackLambdaLogs")

