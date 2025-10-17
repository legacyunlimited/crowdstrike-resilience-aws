from aws_cdk import (
    Stack,
    aws_ec2 as ec2,
    aws_autoscaling as autoscaling,
    aws_elasticloadbalancingv2 as elbv2,
    aws_cloudwatch as cloudwatch,
    aws_iam as iam,
    Duration,
    CfnOutput,
)
from constructs import Construct


class ComputeStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, vpc, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # ---------------------------
        # Security Groups
        # ---------------------------
        alb_sg = ec2.SecurityGroup(
            self, "AlbSecurityGroup",
            vpc=vpc,
            description="Security group for the ALB",
            allow_all_outbound=True
        )
        alb_sg.add_ingress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(80), "Allow inbound HTTP")

        instance_sg = ec2.SecurityGroup(
            self, "InstanceSecurityGroup",
            vpc=vpc,
            description="Security group for EC2 instances",
            allow_all_outbound=True
        )
        instance_sg.add_ingress_rule(alb_sg, ec2.Port.tcp(80), "Allow ALB to reach EC2 instances")

        # ---------------------------
        # IAM Role for EC2
        # ---------------------------
        role = iam.Role(
            self, "InstanceRole",
            assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name("AmazonSSMManagedInstanceCore"),
                iam.ManagedPolicy.from_aws_managed_policy_name("CloudWatchAgentServerPolicy")
            ]
        )

        # ---------------------------
        # Launch Template
        # ---------------------------
        launch_template = ec2.LaunchTemplate(
            self, "AppLaunchTemplate",
            instance_type=ec2.InstanceType("t3.micro"),
            machine_image=ec2.MachineImage.latest_amazon_linux2023(),
            role=role,
            security_group=instance_sg,
            detailed_monitoring=True,
            user_data=ec2.UserData.custom("""#!/bin/bash
                sudo dnf update -y
                sudo dnf install -y httpd
                echo '<h1>Hello from Auto Scaling Group via Launch Template!</h1>' > /var/www/html/index.html
                systemctl enable httpd
                systemctl start httpd
            """)
        )

        # ---------------------------
        # Auto Scaling Group (Launch Template)
        # ---------------------------
        asg = autoscaling.AutoScalingGroup(
            self, "AppAutoScalingGroup",
            vpc=vpc,
            min_capacity=1,
            max_capacity=2,
            desired_capacity=1,
            launch_template=launch_template,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PUBLIC)
        )

        # ---------------------------
        # Application Load Balancer
        # ---------------------------
        alb = elbv2.ApplicationLoadBalancer(
            self, "AppLoadBalancer",
            vpc=vpc,
            internet_facing=True,
            security_group=alb_sg
        )

        listener = alb.add_listener("Listener", port=80, open=True)

        listener.add_targets(
            "AppFleetGroup",
            port=80,
            targets=[asg],
            health_check=elbv2.HealthCheck(
                path="/",
                interval=Duration.seconds(30),
                timeout=Duration.seconds(5),
                healthy_threshold_count=2,
                unhealthy_threshold_count=5
            )
        )

        # ---------------------------
        # CloudWatch Alarm
        # ---------------------------
        cpu_metric = cloudwatch.Metric(
            namespace="AWS/EC2",
            metric_name="CPUUtilization",
            dimensions_map={
                "AutoScalingGroupName": asg.auto_scaling_group_name
            },
            period=Duration.minutes(1),
            statistic="Average"
        )

        cloudwatch.Alarm(
            self, "HighCPUAlarm",
            metric=cpu_metric,
            threshold=80,
            evaluation_periods=2,
            datapoints_to_alarm=2,
            comparison_operator=cloudwatch.ComparisonOperator.GREATER_THAN_THRESHOLD,
            alarm_description="Alarm when average CPU exceeds 80%"
        )

        # ---------------------------
        # Auto Scaling Policy
        # ---------------------------
        asg.scale_on_cpu_utilization(
            "ScaleOutPolicy",
            target_utilization_percent=70
        )

        # ---------------------------
        # Stack Output
        # ---------------------------
        CfnOutput(
            self, "LoadBalancerDNS",
            value=alb.load_balancer_dns_name,
            description="Public DNS name of the Application Load Balancer"
        )

