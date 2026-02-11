import datetime
from contextlib import asynccontextmanager
from typing import Any

from fastapi import  FastAPI, HTTPException, status
from scalar_fastapi import get_scalar_api_reference

#from .database import Database
from .database.models import Shipment, ShipmentStatus

from .database.session import SessionDep, create_db_tables
from .schemas import ShipmentCreate, ShipmentRead, ShipmentUpdate


@asynccontextmanager
async def lifespan_handler(app: FastAPI):
    create_db_tables()
    yield

app = FastAPI(lifespan=lifespan_handler)
# uvicorn main:app --reload

shipments = {
    1: {"weight": 1.4, "content": "toy", "destination": 21, "status": "in_transit"},
    2: {"weight": 1.2, "content": "bottle", "destination": 22, "status": "in_transit"},
    3: {"weight": 4.2, "content": "candies", "destination": 23, "status": "in_transit"},
}


# @app.get("/shipment/latest")
# def get_latest_shipment()-> dict[str, str|int |float]:
#     id = max(shipments.keys())
#     return shipments[id]

@app.get("/shipment", response_model= ShipmentRead)
#def get_shipment(id: int | None = None) -> dict[str, str | int | float]:
def get_shipment(id: int, session: SessionDep):
    shipment = session.get(Shipment, id)

    if shipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Given id doesn't exist"
        )
    return shipment

@app.post("/shipment", response_model= None)
def submit_shipment(shipment: ShipmentCreate, session: SessionDep) -> dict[str, int]:
    new_shipment = Shipment(
        **shipment.model_dump(),
        status =ShipmentStatus.placed,
        estimated_delivery = datetime.datetime.now() + datetime.timedelta(days=3)
    )
    session.add(new_shipment)
    session.commit()
    session.refresh(new_shipment)
    
    return {"id": new_shipment.id}

@app.put("/shipments")
def override_shipment(
    id: int, content: str, weight: float, destination: int, status: str
) -> dict[str, Any]:
    if id not in shipments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Given id doesn't exist"
        )
    shipments[id] = {
        "content": content,
        "weight": weight,
        "destination": destination,
        "status": status,
    }
    return shipments[id]

# @app.patch("/status_update")
# def update_status(id: int, body:dict[str,Any]):
#      #update data with given fields
#      shipments[id].update(body)
#      return shipments[id]

@app.patch("/update", response_model = ShipmentRead)
def update_shipment(id: int, shipment_update:ShipmentUpdate, session: SessionDep):
    
    update= shipment_update.model_dump(exclude_none = True)

    if not update:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail= "No data provided to update"
        )
    shipment = session.get(Shipment, id)
    shipment.sqlmodel_update(update)

    session.add(shipment)
    session.commit()
    session.refresh(shipment)
    
    return shipment


@app.delete("/shipment")
def delete_shipment(id: int, session: SessionDep) -> dict[str, str]:
    
    session.delete(
        session.get(Shipment, id)
    )

    session.commit()
    return {"detail": f"shipment with id #{id} is deleted"}



@app.get("/scalar", include_in_schema=False)
def get_scalar_doc():
    return get_scalar_api_reference(openapi_url=app.openapi_url, title="Scalar api")
