#!/usr/bin/env python3
"""CDK app for AWS Lambda Observability demonstration."""

import aws_cdk as cdk

from stacks.baseline_stack import BaselineStack
from stacks.observability_stack import ObservabilityStack


app = cdk.App()

# Baseline stack - demonstrates the problem (no observability)
BaselineStack(app, "BaselineStack")

# Observability stack - demonstrates the solution (with Powertools)
ObservabilityStack(app, "ObservabilityStack",
    # If you don't specify 'env', this stack will be environment-agnostic.
    # Account/Region-dependent features and context lookups will not work,
    # but a single synthesized template can be deployed anywhere.

    # Uncomment the next line to specialize this stack for the AWS Account
    # and Region that are implied by the current CLI configuration.

    # env=cdk.Environment(
    #     account=os.getenv('CDK_DEFAULT_ACCOUNT'),
    #     region=os.getenv('CDK_DEFAULT_REGION')
    # ),

    # Uncomment the next line if you know exactly what Account and Region you
    # want to deploy the stack to. */

    #env=cdk.Environment(account='123456789012', region='us-east-1'),

    # For more information, see https://docs.aws.amazon.com/cdk/latest/guide/environments.html
    )

app.synth()
