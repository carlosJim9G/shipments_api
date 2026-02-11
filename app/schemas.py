import datetime
from pydantic import BaseModel, Field

from .database.models import ShipmentStatus

class BaseShipment(BaseModel):
     content : str = Field(
          description="Content of the shipment",
          max_length= 100
          )
     weight : float = Field(
          description="Weight of the shipment in kg",
          le = 25, 
          ge = 1
          )
     destination : int #| None = Field(default=None)

class ShipmentRead(BaseShipment):
     status : ShipmentStatus
     estimated_delivery: datetime.datetime

class ShipmentCreate(BaseShipment):
     pass

class ShipmentUpdate(BaseModel):
     status : ShipmentStatus | None = Field(default=None)
     estimated_delivery: datetime.datetime | None = Field(default=None)


# class Shipment(BaseModel):
#      content : str = Field(
#           description="Content of the shipment",
#           max_length= 100
#           )
#      weight : float = Field(
#           description="Weight of the shipment in kg",
#           le = 25, 
#           ge = 1
#           )
#      destination : int #| None = Field(default=None)
#      status : ShipmentStatus
