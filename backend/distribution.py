
from fastapi import APIRouter, HTTPException
from uuid import uuid4
from datetime import datetime, timezone
from botocore.exceptions import ClientError

from backend.models import AllocationCreate
from backend.storage import (
    get_item,
    get_all_items,
    update_item,
    create_allocation_transaction
)

router = APIRouter(
    prefix="/allocations",
    tags=["Distribution"]
)


# CREATE ALLOCATION
@router.post("/")
def create_allocation(data: AllocationCreate):

    request = get_item(
        f"REQUEST#{data.request_id}",
        "DETAILS"
    )

    donation = get_item(
        f"DONATION#{data.donation_id}",
        "DETAILS"
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    if not donation:
        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    if request["status"] not in ["pending", "approved"]:
        raise HTTPException(
            status_code=400,
            detail="Request is not available for allocation"
        )

    if donation["status"] != "available":
        raise HTTPException(
            status_code=400,
            detail="Donation is not available"
        )

    if request["item_type"] != donation["item_type"]:
        raise HTTPException(
            status_code=400,
            detail="Item types do not match"
        )

    if (
        request["location"].strip().casefold()
        != donation["location"].strip().casefold()
    ):
        raise HTTPException(
            status_code=400,
            detail="Locations do not match"
        )

    if data.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Allocation quantity must be greater than zero"
        )

    remaining_request = (
        request["quantity"] - request["allocated_quantity"]
    )

    if data.quantity > remaining_request:
        raise HTTPException(
            status_code=400,
            detail=f"Only {remaining_request} items are still needed"
        )

    if data.quantity > donation["available_quantity"]:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Only {donation['available_quantity']} "
                "items are available"
            )
        )

    new_donation_quantity = (
        donation["available_quantity"] - data.quantity
    )

    new_request_quantity = (
        request["allocated_quantity"] + data.quantity
    )

    donation_status = (
        "depleted"
        if new_donation_quantity == 0
        else "available"
    )

    request_status = (
        "fulfilled"
        if new_request_quantity >= request["quantity"]
        else "approved"
    )

    allocation = {
        "allocation_id": str(uuid4()),
        "request_id": data.request_id,
        "donation_id": data.donation_id,
        "quantity": data.quantity,
        "status": "allocated",
        "request_quantity": request["quantity"]
    }

    try:
        create_allocation_transaction(
            donation_id=data.donation_id,
            request_id=data.request_id,
            quantity=data.quantity,
            donation_available=new_donation_quantity,
            donation_status=donation_status,
            request_allocated=new_request_quantity,
            request_status=request_status,
            allocation=allocation
        )

    except ClientError as error:

        error_code = (
            error.response
            .get("Error", {})
            .get("Code")
        )

        error_message = (
            error.response
            .get("Error", {})
            .get("Message")
        )

        print("DYNAMODB ERROR:", error_code, error_message)

        if error_code == "TransactionCanceledException":
            raise HTTPException(
                status_code=409,
                detail="Allocation transaction cancelled"
            )

        raise HTTPException(
            status_code=500,
            detail=f"DynamoDB error: {error_code} - {error_message}"
        )

    allocation.pop("request_quantity")

    return {
        "message": "Donation allocated successfully",
        "allocation": allocation,
        "remaining_donation_quantity": new_donation_quantity,
        "remaining_request_quantity": (
            request["quantity"] - new_request_quantity
        )
    }


# GET ALL ALLOCATIONS
@router.get("/")
def get_allocations():

    allocations = get_all_items("ALLOCATION")

    return [
        {
            key: value
            for key, value in allocation.items()
            if key not in ("PK", "SK", "entity_type")
        }
        for allocation in allocations
    ]


# MARK ALLOCATION AS DISTRIBUTED
@router.put("/{allocation_id}/distribute")
def mark_as_distributed(allocation_id: str):

    allocation = get_item(
        f"ALLOCATION#{allocation_id}",
        "DETAILS"
    )

    if not allocation:
        raise HTTPException(
            status_code=404,
            detail="Allocation not found"
        )

    if allocation["status"] == "distributed":
        raise HTTPException(
            status_code=400,
            detail="This allocation has already been distributed"
        )

    if allocation["status"] != "allocated":
        raise HTTPException(
            status_code=400,
            detail="Only allocated donations can be distributed"
        )

    distributed_at = datetime.now(
        timezone.utc
    ).isoformat()

    try:
        update_item(
            f"ALLOCATION#{allocation_id}",
            "DETAILS",
            {
                "status": "distributed",
                "distributed_at": distributed_at
            }
        )

    except ClientError as error:
        print("Distribution update error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to update distribution status"
        )

    return {
        "message": "Donation marked as distributed successfully",
        "allocation_id": allocation_id,
        "status": "distributed",
        "distributed_at": distributed_at
    }
