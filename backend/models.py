
from pydantic import BaseModel, Field, EmailStr
from typing import Literal, Optional


# USER REGISTRATION
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    role: Literal["donor", "volunteer", "ngo"]
    location: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    organization_name: Optional[str] = None


# USER LOGIN
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


# TOKEN RESPONSE
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DonationCreate(BaseModel):
    donor_id: str
    item_type: Literal[
        "blanket", "sweater", "winter_clothes", "other"
    ]
    quantity: int = Field(gt=0)
    location: str = Field(min_length=2, max_length=150)
    description: Optional[str] = None
    image_key: Optional[str] = None


class DonationUpdate(BaseModel):
    item_type: Optional[
        Literal["blanket", "sweater", "winter_clothes", "other"]
    ] = None
    quantity: Optional[int] = Field(default=None, gt=0)
    location: Optional[str] = Field(
        default=None, min_length=2, max_length=150
    )
    description: Optional[str] = None


class BeneficiaryRequestCreate(BaseModel):
    volunteer_id: str
    item_type: Literal[
        "blanket", "sweater", "winter_clothes", "other"
    ]
    quantity: int = Field(gt=0)
    location: str = Field(min_length=2, max_length=150)
    urgency: Literal["low", "medium", "high"] = "medium"
    description: Optional[str] = None


class BeneficiaryRequestUpdate(BaseModel):
    item_type: Optional[
        Literal["blanket", "sweater", "winter_clothes", "other"]
    ] = None
    quantity: Optional[int] = Field(default=None, gt=0)
    location: Optional[str] = Field(
        default=None, min_length=2, max_length=150
    )
    urgency: Optional[Literal["low", "medium", "high"]] = None
    description: Optional[str] = None
    status: Optional[
        Literal["pending", "approved", "fulfilled", "cancelled"]
    ] = None


class AllocationCreate(BaseModel):
    request_id: str
    donation_id: str
    quantity: int = Field(gt=0)
