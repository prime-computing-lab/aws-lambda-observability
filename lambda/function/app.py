"""
AWS Lambda function demonstrating production-grade observability with Powertools.
Includes structured logging, X-Ray tracing, custom metrics, and DynamoDB integration.
"""

import json
import os
import random
import time

import boto3
from aws_lambda_powertools import Logger, Tracer, Metrics
from aws_lambda_powertools.metrics import MetricUnit

# Initialize Powertools
# Service name is fetched from POWERTOOLS_SERVICE_NAME env var
logger = Logger()
tracer = Tracer()
metrics = Metrics()

# Initialize DynamoDB client
# X-Ray will automatically trace DynamoDB calls when tracing is enabled
dynamodb = boto3.resource('dynamodb')
orders_table = dynamodb.Table(os.environ['ORDERS_TABLE_NAME'])

@tracer.capture_method
def process_order(order_id):
    """
    Simulates a business logic step with various failure scenarios for observability demo.
    """
    logger.info(f"Processing order: {order_id}")

    # Simulate some latency
    sleep_time = random.uniform(0.1, 0.5)
    time.sleep(sleep_time)

    # Simulate various error scenarios (30% total failure rate for demo purposes)
    error_chance = random.random()

    if error_chance < 0.15:  # 15% chance - inventory lock
        raise ValueError(f"Failed to process order {order_id} due to inventory lock.")
    elif error_chance < 0.25:  # 10% chance - payment issues
        raise ValueError(f"Payment authorization failed for order {order_id}.")
    elif error_chance < 0.30:  # 5% chance - system error
        raise RuntimeError(f"Database connection timeout while processing order {order_id}.")

    return {"status": "processed", "processing_time": sleep_time}


@tracer.capture_method
def save_order_to_db(order_id, result):
    """
    Save order result to DynamoDB.
    X-Ray will automatically trace this DynamoDB call!
    """
    logger.info(f"Saving order {order_id} to database")

    orders_table.put_item(
        Item={
            'order_id': order_id,
            'status': result['status'],
            'processing_time': str(result['processing_time']),
            'timestamp': str(time.time())
        }
    )

    logger.info("Order successfully saved to database")

@logger.inject_lambda_context(log_event=True) # Logs the incoming event
@tracer.capture_lambda_handler                # Traces the handler execution
@metrics.log_metrics                          # Flushes metrics to CloudWatch
def lambda_handler(event, context):
    """
    Main Lambda entry point.
    """
    
    # Extract order ID (simulated)
    order_id = event.get("order_id", "unknown-order")
    
    # Add persistent attributes to all logs in this execution
    logger.append_keys(order_id=order_id)
    
    # Add custom metric
    metrics.add_metric(name="OrderReceived", unit=MetricUnit.Count, value=1)
    
    try:
        # Annotate trace with business data for filtering in X-Ray console
        tracer.put_annotation(key="OrderId", value=order_id)
        
        # Call business logic
        result = process_order(order_id)

        # Save order to DynamoDB (X-Ray will trace this!)
        save_order_to_db(order_id, result)

        # Log success
        logger.info(f"Order {order_id} completed successfully", extra={"details": result})
        metrics.add_metric(name="OrderSuccess", unit=MetricUnit.Count, value=1)
        
        return {
            "statusCode": 200,
            "body": json.dumps(result)
        }

    # Error handling strategy:
    # - Catch and return error responses (Lambda invocation succeeds, X-Ray shows 200)
    # - Subsegments with exceptions are marked as "Fault" by X-Ray automatically
    # - Add annotations/metadata to make errors searchable in X-Ray console
    # - For async invocations (SQS/EventBridge), consider re-raising to trigger retries
    except ValueError as e:
        # Determine specific error code from message
        error_msg = str(e)
        if "inventory lock" in error_msg.lower():
            error_code = "INVENTORY_LOCK"
        elif "payment" in error_msg.lower():
            error_code = "PAYMENT_FAILED"
        else:
            error_code = "BUSINESS_ERROR"

        # Log with structured error information
        logger.exception(
            f"Business error for order {order_id}",
            extra={
                "error_type": "business_error",
                "error_code": error_code
            }
        )

        # Add error details to X-Ray trace
        tracer.put_annotation(key="ErrorType", value="ValueError")
        tracer.put_annotation(key="ErrorCode", value=error_code)
        tracer.put_metadata(key="error_details", value={
            "error": error_msg,
            "order_id": order_id,
            "error_code": error_code
        })

        # Record failed metric
        metrics.add_metric(name="OrderFailed", unit=MetricUnit.Count, value=1)

        return {
            "statusCode": 500,
            "body": json.dumps({"error": error_msg})
        }
    except RuntimeError as e:
        # System/infrastructure errors
        error_msg = str(e)
        logger.exception(
            f"System error for order {order_id}",
            extra={
                "error_type": "system_error",
                "error_code": "INFRASTRUCTURE_ERROR"
            }
        )

        # Add error details to X-Ray trace
        tracer.put_annotation(key="ErrorType", value="RuntimeError")
        tracer.put_annotation(key="ErrorCode", value="INFRASTRUCTURE_ERROR")
        tracer.put_metadata(key="error_details", value={
            "error": error_msg,
            "order_id": order_id
        })

        # Record failed metric
        metrics.add_metric(name="OrderFailed", unit=MetricUnit.Count, value=1)

        return {
            "statusCode": 503,
            "body": json.dumps({"error": "Service temporarily unavailable"})
        }
    except Exception as e:
        # Log with structured error information
        logger.exception(
            "Unexpected error",
            extra={
                "error_type": "system_error",
                "error_class": e.__class__.__name__
            }
        )

        # Add error details to X-Ray trace
        tracer.put_annotation(key="ErrorType", value=e.__class__.__name__)
        tracer.put_metadata(key="error_details", value={
            "error": str(e),
            "order_id": order_id
        })

        # Record failed metric
        metrics.add_metric(name="OrderFailed", unit=MetricUnit.Count, value=1)

        return {
            "statusCode": 500,
            "body": json.dumps({"error": "Internal Server Error"})
        }
