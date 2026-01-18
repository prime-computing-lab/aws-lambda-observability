import json
import time
import random
import logging

# Standard Python Logging setup
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def process_order(order_id):
    """
    Simulates a business logic step.
    """
    print(f"Processing order: {order_id}") # Using print (bad practice)
    
    # Simulate some latency
    sleep_time = random.uniform(0.1, 0.5)
    time.sleep(sleep_time)
    
    # Simulate an occasional error
    if random.random() < 0.1:  # 10% chance of failure
        raise ValueError(f"Failed to process order {order_id}")
        
    return {"status": "processed", "processing_time": sleep_time}

def lambda_handler(event, context):
    """
    Main Lambda entry point.
    """
    print("Function started") # Plain text log
    print(f"Event: {json.dumps(event)}")
    
    order_id = event.get("order_id", "unknown-order")
    
    try:
        result = process_order(order_id)
        logger.info(f"Order {order_id} completed successfully")
        
        return {
            "statusCode": 200,
            "body": json.dumps(result)
        }
        
    except Exception as e:
        print(f"Error: {str(e)}") # Hard to search in CloudWatch
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
