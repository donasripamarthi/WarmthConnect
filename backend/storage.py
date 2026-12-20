
import os
import boto3

from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError


AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
TABLE_NAME = os.getenv("DYNAMODB_TABLE", "WarmthConnect")

dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION
)

table = dynamodb.Table(TABLE_NAME)
client = boto3.client(
    "dynamodb",
    region_name=AWS_REGION
)

serializer = TypeSerializer()


# Convert Python values into DynamoDB AttributeValues
def serialize_item(item):
    return {
        key: serializer.serialize(value)
        for key, value in item.items()
    }


# Save a record
def save_item(pk, sk, data):
    item = {
        "PK": pk,
        "SK": sk,
        **data
    }

    table.put_item(Item=item)
    return item


# Get one record
def get_item(pk, sk):
    response = table.get_item(
        Key={
            "PK": pk,
            "SK": sk
        }
    )

    return response.get("Item")


# Get all records of a particular type
def get_all_items(entity_type):
    response = table.scan(
        FilterExpression="entity_type = :type",
        ExpressionAttributeValues={
            ":type": entity_type
        }
    )

    return response.get("Items", [])


# Delete a record
def delete_item(pk, sk):
    table.delete_item(
        Key={
            "PK": pk,
            "SK": sk
        }
    )


# Update a record
def update_item(pk, sk, updates):

    if not updates:
        return

    update_expression = "SET " + ", ".join(
        f"#{key} = :{key}"
        for key in updates
    )

    expression_names = {
        f"#{key}": key
        for key in updates
    }

    expression_values = {
        f":{key}": value
        for key, value in updates.items()
    }

    table.update_item(
        Key={
            "PK": pk,
            "SK": sk
        },
        UpdateExpression=update_expression,
        ExpressionAttributeNames=expression_names,
        ExpressionAttributeValues=expression_values
    )


# Atomic donation allocation transaction
def create_allocation_transaction(
    donation_id,
    request_id,
    quantity,
    donation_available,
    donation_status,
    request_allocated,
    request_status,
    allocation
):

    request_remaining_limit = (
        allocation["request_quantity"] - quantity
    )

    transact_items = [

        # Update donation
        {
            "Update": {
                "TableName": TABLE_NAME,

                "Key": serialize_item({
                    "PK": f"DONATION#{donation_id}",
                    "SK": "DETAILS"
                }),

                "UpdateExpression": (
                    "SET available_quantity = :available, "
                    "#status = :status"
                ),

                "ConditionExpression": (
                    "#status = :available_status "
                    "AND available_quantity >= :quantity"
                ),

                "ExpressionAttributeNames": {
                    "#status": "status"
                },

                "ExpressionAttributeValues": serialize_item({
                    ":available": int(donation_available),
                    ":status": donation_status,
                    ":available_status": "available",
                    ":quantity": int(quantity)
                })
            }
        },

        # Update beneficiary request
        {
            "Update": {
                "TableName": TABLE_NAME,

                "Key": serialize_item({
                    "PK": f"REQUEST#{request_id}",
                    "SK": "DETAILS"
                }),

                "UpdateExpression": (
                    "SET allocated_quantity = :allocated, "
                    "#status = :status"
                ),

                "ConditionExpression": (
                    "#status IN (:pending, :approved) "
                    "AND allocated_quantity <= :max_allocated"
                ),

                "ExpressionAttributeNames": {
                    "#status": "status"
                },

                "ExpressionAttributeValues": serialize_item({
                    ":allocated": int(request_allocated),
                    ":status": request_status,
                    ":pending": "pending",
                    ":approved": "approved",
                    ":max_allocated": int(request_remaining_limit)
                })
            }
        },

        # Create allocation record
        {
            "Put": {
                "TableName": TABLE_NAME,

                "Item": serialize_item({
                    "PK": f"ALLOCATION#{allocation['allocation_id']}",
                    "SK": "DETAILS",
                    "entity_type": "ALLOCATION",
                    **{
                        key: value
                        for key, value in allocation.items()
                        if key != "request_quantity"
                    }
                }),

                "ConditionExpression": (
                    "attribute_not_exists(PK)"
                )
            }
        }
    ]

    # Execute transaction
    try:
        client.transact_write_items(
            TransactItems=transact_items
        )

    except ClientError as error:
        print("\n========== TRANSACTION ERROR ==========")
        print("Error:", error.response.get("Error"))
        print(
            "Cancellation reasons:",
            error.response.get("CancellationReasons")
        )
        print("=======================================\n")

        raise
