"""CDK stack for AWS Lambda with full observability features."""

from aws_cdk import (
    Stack,
    aws_lambda as _lambda,
    aws_dynamodb as dynamodb,
    Duration,
    RemovalPolicy,
    CfnOutput
)
from constructs import Construct


class ObservabilityStack(Stack):
    """
    ObservabilityStack deploys a Lambda function with production-grade observability:
    - Structured JSON logging with AWS Lambda Powertools
    - X-Ray distributed tracing
    - Custom CloudWatch metrics
    - DynamoDB integration for X-Ray service map demonstration
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # 1. Create DynamoDB table for order storage
        # This demonstrates X-Ray tracing across multiple services
        orders_table = dynamodb.Table(self, "OrdersTable",
            partition_key=dynamodb.Attribute(
                name="order_id",
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,  # Free tier friendly
            removal_policy=RemovalPolicy.DESTROY,  # Clean up for demo
            table_name="orders-demo-table"
        )

        # 1. Create the Lambda Layer for Powertools
        # Note: We assume the user has run 'pip install' into the layer directory
        # See setup_layer.sh
        powertools_layer = _lambda.LayerVersion(self, "PowertoolsLayer",
            code=_lambda.Code.from_asset("lambda/layers/powertools"),
            compatible_runtimes=[_lambda.Runtime.PYTHON_3_12],
            description="A layer containing AWS Lambda Powertools for Python",
            layer_version_name="aws-lambda-powertools-python-layer"
        )

        # 2. Create the Lambda Function
        function_name = "observable-function"

        my_function = _lambda.Function(self, "ObservableFunction",
            runtime=_lambda.Runtime.PYTHON_3_12,
            architecture=_lambda.Architecture.ARM_64,
            handler="app.lambda_handler",
            code=_lambda.Code.from_asset("lambda/function"),
            layers=[powertools_layer],
            tracing=_lambda.Tracing.ACTIVE,  # Enable X-Ray Tracing
            environment={
                "POWERTOOLS_SERVICE_NAME": "order-processor",
                "POWERTOOLS_METRICS_NAMESPACE": "MyEcommerceApp",
                "LOG_LEVEL": "INFO",
                "ORDERS_TABLE_NAME": orders_table.table_name  # Pass table name to Lambda
            },
            timeout=Duration.seconds(10),
            function_name=function_name
        )

        # 3. Grant Lambda permissions to read/write DynamoDB table
        # X-Ray will automatically trace these DynamoDB calls
        orders_table.grant_read_write_data(my_function)

        # 4. Outputs
        CfnOutput(self, "FunctionArn", value=my_function.function_arn)
        CfnOutput(self, "FunctionName", value=my_function.function_name)
        CfnOutput(self, "OrdersTableName", value=orders_table.table_name,
            description="DynamoDB table for storing order results"
        )
