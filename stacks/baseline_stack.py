from aws_cdk import (
    Stack,
    aws_lambda as _lambda,
    Duration,
    CfnOutput
)
from constructs import Construct

class BaselineStack(Stack):
    """
    Baseline Lambda function WITHOUT observability features.
    This demonstrates the problems with print statements and unstructured logging.
    Used for comparison in the video to show the pain before introducing Powertools.
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Create the Lambda Function WITHOUT any observability features
        function_name = "baseline-function"

        baseline_function = _lambda.Function(self, "BaselineFunction",
            runtime=_lambda.Runtime.PYTHON_3_12,
            architecture=_lambda.Architecture.ARM_64,
            handler="app_baseline.lambda_handler",
            code=_lambda.Code.from_asset("lambda/function"),
            # NO TRACING - This is the key difference
            # tracing=_lambda.Tracing.ACTIVE,  # Commented out!
            environment={
                "LOG_LEVEL": "INFO"
            },
            timeout=Duration.seconds(10),
            function_name=function_name
        )

        # Outputs
        CfnOutput(self, "BaselineFunctionArn", value=baseline_function.function_arn)
        CfnOutput(self, "BaselineFunctionName", value=baseline_function.function_name)
