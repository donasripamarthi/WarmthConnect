
from fastapi import APIRouter, HTTPException
from uuid import uuid4

from backend.models import DonationCreate, DonationUpdate
from backend.storage import (
    save_item,
    get_item,
    get_all_items,
    update_item,
    delete_item
)

router = APIRouter(prefix="/donations", tags=["Donations"])


def clean_item(item):
    if not item:
        return None

    return {
        key: value
        for key, value in item.items()
        if key not in ("PK", "SK", "entity_type")
    }


@router.post("/")
def create_donation(data: DonationCreate):

    donor = get_item(
        f"USER#{data.donor_id}",
        "PROFILE"
    )

    if not donor or donor.get("role") != "donor":
        raise HTTPException(
            status_code=404,
            detail="Valid donor not found"
        )

    donation_id = str(uuid4())

    donation = {
        "entity_type": "DONATION",
        "donation_id": donation_id,
        "donor_id": data.donor_id,
        "item_type": data.item_type,
        "quantity": data.quantity,
        "available_quantity": data.quantity,
        "location": data.location,
        "description": data.description,
        "status": "available",
        "image_key": data.image_key
    }

    save_item(
        f"DONATION#{donation_id}",
        "DETAILS",
        donation
    )

    return {
        "message": "Donation registered successfully",
        "donation": donation
    }


@router.get("/")
def get_donations():

    items = get_all_items("DONATION")

    return [clean_item(item) for item in items]


@router.get("/{donation_id}")
def get_donation(donation_id: str):

    donation = get_item(
        f"DONATION#{donation_id}",
        "DETAILS"
    )

    if not donation:
        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    return clean_item(donation)


@router.put("/{donation_id}")
def update_donation(donation_id: str, data: DonationUpdate):

    donation = get_item(
        f"DONATION#{donation_id}",
        "DETAILS"
    )

    if not donation:
        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    updates = data.model_dump(exclude_unset=True)

    if "quantity" in updates:
        allocated = (
            donation["quantity"] -
            donation["available_quantity"]
        )

        if updates["quantity"] < allocated:
            raise HTTPException(
                status_code=400,
                detail="Quantity cannot be less than the already allocated quantity"
            )

        updates["available_quantity"] = updates["quantity"] - allocated

    updated_donation = {**donation, **updates}

    if updated_donation["available_quantity"] == 0:
        updates["status"] = "depleted"
    else:
        updates["status"] = "available"

    update_item(
        f"DONATION#{donation_id}",
        "DETAILS",
        updates
    )

    updated_donation.update(updates)

    return {
        "message": "Donation updated successfully",
        "donation": clean_item(updated_donation)
    }


@router.delete("/{donation_id}")
def delete_donation(donation_id: str):

    donation = get_item(
        f"DONATION#{donation_id}",
        "DETAILS"
    )

    if not donation:
        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    allocations = get_all_items("ALLOCATION")

    if any(
        a.get("donation_id") == donation_id
        for a in allocations
    ):
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a donation that has allocation records"
        )

    delete_item(
        f"DONATION#{donation_id}",
        "DETAILS"
    )

    return {
        "message": "Donation deleted successfully"
    }
