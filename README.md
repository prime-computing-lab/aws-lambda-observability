# AWS Lambda Observability Demo

This repository contains the source code for the "AWS Lambda Observability" video tutorial. It demonstrates how to transform a standard Lambda function with basic logging into a production-grade observable service using **AWS Lambda Powertools**, **AWS X-Ray**, and **Amazon CloudWatch**.

## Overview

The project includes two versions of the same application (an Order Processor):

1.  **Baseline Stack (`BaselineStack`)**: The "before" state. Uses standard `print()` statements, no structured logging, no tracing, and hard-to-debug logs.
2.  **Observability Stack (`ObservabilityStack`)**: The "after" state. Uses AWS Lambda Powertools to implement:
    *   **Structured Logging (JSON)**: Automatically injects context (Request ID, cold start status) and makes logs queryable.
    *   **Distributed Tracing (X-Ray)**: Visualizes the request path through Lambda and DynamoDB.
    *   **Custom Metrics**: Tracks business metrics (e.g., `OrderFailed`, `OrderSuccess`) in CloudWatch.

## Prerequisites

*   **AWS CLI** installed and configured with appropriate permissions.
*   **AWS CDK CLI** installed (`npm install -g aws-cdk`).
*   **Python 3.12+** installed.
*   **Docker** (optional, but recommended for some CDK operations, though not strictly required for this Python-based layer setup).

## Setup

1.  **Clone the repository** (if you haven't already).

2.  **Create and activate a virtual environment**:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install CDK dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Prepare the Lambda Layer**:
    This step installs the AWS Lambda Powertools library into a local folder structure that CDK will upload as a Lambda Layer.
    ```bash
    chmod +x setup_layer.sh
    ./setup_layer.sh
    ```
    *Note: This script installs dependencies into `lambda/layers/powertools/python`.*

## Deployment

### 1. Deploy the Baseline (Optional)
To see the "broken" state with plain text logs:

```bash
cdk deploy BaselineStack
```

*   **Function Name**: `baseline-function`
*   **Test**: Invoke it in the AWS Console. View CloudWatch Logs to see the unstructured output.

### 2. Deploy the Observable Solution
To deploy the enhanced version with Powertools:

```bash
cdk deploy ObservabilityStack
```

*   **Function Name**: `observable-function`
*   **Resources Created**:
    *   Lambda Function with Powertools Layer
    *   DynamoDB Table (`orders-demo-table`)
    *   X-Ray Tracing enabled

## How to Test

1.  **Generate Traffic**:
    Go to the AWS Lambda Console, select `observable-function`, and run a Test event:
    ```json
    {
      "order_id": "order-123"
    }
    ```
    Run it multiple times (e.g., 10-20 times) to generate enough data for X-Ray and Metrics.
    *Note: The function is programmed to fail randomly (approx. 10% of the time) to demonstrate error handling and metric alerts.*

2.  **Explore Results**:
    *   **CloudWatch Logs**: View the log streams. Notice the JSON format and the `function_request_id` field. Use **Logs Insights** to query errors easily.
    *   **X-Ray Traces**: Go to CloudWatch > X-Ray traces > Service map. You will see the node map connecting the Client -> Lambda -> DynamoDB.
    *   **Metrics**: Go to CloudWatch > Metrics > All metrics > `MyEcommerceApp`. You will see custom business metrics like `OrderReceived` and `OrderFailed`.

## Cleanup

To avoid incurring future charges, destroy the resources when you are done:

```bash
cdk destroy --all
```

## Project Structure

*   `app.py`: Entry point for the CDK application.
*   `stacks/`: Contains the CDK infrastructure definitions.
*   `lambda/function/`: Python source code for the Lambda functions.
    *   `app_baseline.py`: Basic code without observability.
    *   `app.py`: Enhanced code with Powertools decorators.
*   `lambda/layers/`: Directory for the Lambda Layer content.
*   `setup_layer.sh`: Helper script to install layer dependencies.

