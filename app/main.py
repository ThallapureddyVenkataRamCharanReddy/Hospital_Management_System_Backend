from sqlalchemy.orm  import DeclarativeBase
from fastapi import FastAPI
from app.core.database import Base, engine
from app.controllers import auth
from app.controllers import room
from app.controllers import room_type
from app.controllers import medicine
from app.controllers import patient
from app.controllers import admission
from app.controllers import prescription
from app.controllers import invoice
from app.controllers import staff



app=FastAPI()


Base.metadata.create_all(bind=engine)

app.include_router(auth.controllers)
app.include_router(room_type.controllers)
app.include_router(room.controllers)
app.include_router(medicine.controllers)
app.include_router(patient.controllers)
app.include_router(admission.controllers)
app.include_router(prescription.controllers)
app.include_router(invoice.invoice_controllers)
app.include_router(staff.staff_controllers)

@app.get("/")
def root():
    return {"message":"App is running"}