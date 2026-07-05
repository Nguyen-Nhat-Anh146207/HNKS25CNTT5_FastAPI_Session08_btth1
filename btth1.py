from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
app = FastAPI()


carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]

class Carrier(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: str


class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: date
    shift: str



@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(carrier: Carrier):

    for c in carriers:
        if c["code"].lower() == carrier.code.lower():
            raise HTTPException(
                status_code=400,
                detail="Carrier code already exists"
            )

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid status"
        )

    new_carrier = {
        "id": len(carriers) + 1,
        "code": carrier.code.strip(),
        "name": carrier.name.strip(),
        "max_weight_capacity": carrier.max_weight_capacity,
        "status": carrier.status
    }

    carriers.append(new_carrier)

    return {
        "message": "Carrier created successfully",
        "data": new_carrier
    }


@app.get("/carriers")
def get_carriers(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_weight: Optional[int] = Query(None, gt=0)
):

    result = carriers

    if keyword:
        result = [
            c for c in result if keyword.lower() in c["code"].lower() or keyword.lower() in c["name"].lower()
        ]

    if status:
        result = [
            c for c in result if c["status"] == status
        ]

    if min_weight is not None:
        result = [
            c for c in result if c["max_weight_capacity"] >= min_weight
        ]

    return result


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):

    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Carrier not found"
    )


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: Carrier):

    index = None

    for i, c in enumerate(carriers):
        if c["id"] == carrier_id:
            index = i
            break

    if index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found"
        )

    for c in carriers:
        if c["code"].lower() == carrier.code.lower() and c["id"] != carrier_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier code already exists"
            )

    # Kiểm tra status
    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )

    carriers[index] = {
        "id": carrier_id,
        "code": carrier.code.strip(),
        "name": carrier.name.strip(),
        "max_weight_capacity": carrier.max_weight_capacity,
        "status": carrier.status
    }

    return {
        "message": "Carrier updated successfully",
        "data": carriers[index]
    }


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):

    for i, carrier in enumerate(carriers):
        if carrier["id"] == carrier_id:
            carriers.pop(i)

            return {
                "message": "Carrier deleted successfully"
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Carrier not found"
    )




@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: Shipment):

    carrier = None

    for c in carriers:
        if c["id"] == shipment.carrier_id:
            carrier = c
            break

    if carrier is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrier not found"
        )

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Carrier is not active"
        )


    if shipment.shift not in ["MORNING", "AFTERNOON", "NIGHT"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid shift"
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shipment weight exceeds carrier capacity"
        )

    for s in shipments:
        if (s["carrier_id"] == shipment.carrier_id and s["dispatch_date"] == str(shipment.dispatch_date) and s["shift"] == shipment.shift
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier already has a shipment on this date and shift"
            )

    new_shipment = {
        "id": len(shipments) + 1,
        "carrier_id": shipment.carrier_id,
        "order_reference": shipment.order_reference.strip(),
        "total_weight": shipment.total_weight,
        "dispatch_date": str(shipment.dispatch_date),
        "shift": shipment.shift
    }

    shipments.append(new_shipment)

    return {
        "message": "Shipment created successfully",
        "data": new_shipment
    }


@app.get("/shipments")
def get_shipments():
    return shipments