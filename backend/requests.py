
from fastapi import APIRouter, HTTPException
from uuid import uuid4

from backend.models import (
    BeneficiaryRequestCreate,
    BeneficiaryRequestUpdate
)

from backend.storage import (
    save_item,
    get_item,
    get_all_items,
    update_item,
    delete_item
)

router = APIRouter(
    prefix="/requests",
    tags=["Beneficiary Requests"]
)


def clean_item(item):
    if not item:
        return None

    return {
        key: value
        for key, value in item.items()
        if key not in ("PK", "SK", "entity_type")
    }


@router.post("/")
def create_request(data: BeneficiaryRequestCreate):

    volunteer = get_item(
        f"USER#{data.volunteer_id}",
        "PROFILE"
    )

    if not volunteer or volunteer.get("role") != "volunteer":
        raise HTTPException(
            status_code=404,
            detail="Valid volunteer not found"
        )

    request_id = str(uuid4())

    request = {
        "entity_type": "REQUEST",
        "request_id": request_id,
        "volunteer_id": data.volunteer_id,
        "item_type": data.item_type,
        "quantity": data.quantity,
        "allocated_quantity": 0,
        "location": data.location,
        "urgency": data.urgency,
        "description": data.description,
        "status": "pending"
    }

    save_item(
        f"REQUEST#{request_id}",
        "DETAILS",
        request
    )

    return {
        "message": "Beneficiary request created successfully",
        "request": request
    }


@router.get("/")
def get_requests():

    items = get_all_items("REQUEST")

    return [clean_item(item) for item in items]


@router.get("/{request_id}")
def get_request(request_id: str):

    request = get_item(
        f"REQUEST#{request_id}",
        "DETAILS"
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    return clean_item(request)


@router.put("/{request_id}")
def update_request(request_id: str, data: BeneficiaryRequestUpdate):

    request = get_item(
        f"REQUEST#{request_id}",
        "DETAILS"
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    updates = data.model_dump(exclude_unset=True)

    if "quantity" in updates:
        if updates["quantity"] < request["allocated_quantity"]:
            raise HTTPException(
                status_code=400,
                detail="Quantity cannot be less than the already allocated quantity"
            )

    if (
        updates.get("status") == "cancelled"
        and request["allocated_quantity"] > 0
    ):
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel a request after donations have been allocated"
        )

    updated_request = {**request, **updates}

    if updated_request["allocated_quantity"] >= updated_request["quantity"]:
        updates["status"] = "fulfilled"

    if updates:
        update_item(
            f"REQUEST#{request_id}",
            "DETAILS",
            updates
        )
        updated_request.update(updates)

    return {
        "message": "Request updated successfully",
        "request": clean_item(updated_request)
    }


@router.delete("/{request_id}")
def delete_request(request_id: str):

    request = get_item(
        f"REQUEST#{request_id}",
        "DETAILS"
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    allocations = get_all_items("ALLOCATION")

    if any(
        allocation.get("request_id") == request_id
        for allocation in allocations
    ):
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a request that has allocation records"
        )

    delete_item(
        f"REQUEST#{request_id}",
        "DETAILS"
    )

    return {
        "message": "Request deleted successfully"
    }
