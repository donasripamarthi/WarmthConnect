
from fastapi import APIRouter, HTTPException

from backend.storage import get_item, get_all_items

router = APIRouter(
    prefix="/matching",
    tags=["Donation Matching"]
)


def clean_item(item):
    if not item:
        return None

    return {
        key: value
        for key, value in item.items()
        if key not in ("PK", "SK", "entity_type")
    }


@router.get("/{request_id}")
def find_matches(request_id: str):

    request = get_item(
        f"REQUEST#{request_id}",
        "DETAILS"
    )

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    if request["status"] not in ["pending", "approved"]:
        raise HTTPException(
            status_code=400,
            detail="This request is not available for matching"
        )

    remaining_quantity = (
        request["quantity"] - request["allocated_quantity"]
    )

    donations = get_all_items("DONATION")

    matches = []

    for donation in donations:

        if (
            donation["item_type"] == request["item_type"]
            and donation["location"].strip().casefold()
                == request["location"].strip().casefold()
            and donation["status"] == "available"
            and donation["available_quantity"] > 0
        ):
            matches.append(clean_item(donation))

    return {
        "request_id": request_id,
        "item_type": request["item_type"],
        "location": request["location"],
        "remaining_quantity": remaining_quantity,
        "matches": matches,
        "message": (
            "Matching donations found"
            if matches
            else "No matching donations found"
        )
    }
