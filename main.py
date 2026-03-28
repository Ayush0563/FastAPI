from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app = FastAPI()

class Patient(BaseModel):
    id : Annotated[str, Field(..., description="Unique identifier for the patient", example="P001")]
    name: Annotated[str, Field(..., description="Full name of the patient", example="John Doe")]
    city: Annotated[str, Field(..., description="City of residence")]
    age: Annotated[int, Field(..., description="Age of the patient", example=30)]
    gender: Annotated[Literal['male','female','others'], Field(..., description="Gender of the patient", example="male")]
    height: Annotated[float, Field(..., description="Height of the patient in cm", example=175.5)]
    weight: Annotated[float, Field(..., description="Weight of the patient in kg", example=70.2)]
    

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)
    
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 24.9:
            return "Normal weight"
        elif 25 <= self.bmi < 29.9:
            return "Overweight"
        else:
            return "Obese"  # <--- This covers 30.0 and above
        
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None)] 
    height: Annotated[Optional[float], Field(default=None)]
    weight: Annotated[Optional[float], Field(default=None)]


def load_data():
    with open('patients.json', 'r') as f:
        data= json.load(f)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)

@app.get("/")
def hello():
    return {"message": "Hello, World!"}

@app.get('/about')
def about():
    return {"message": "This is a simple FastAPI application."}

@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description ="ID of the patient in the DB", example ='P001')):
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")


@app.get('/sort')

def sort_patients(sort_by: str = Query(..., description="Field to sort by (e.g., height, weight)"), order: str = Query('asc',description="Sort order (asc or desc))")):
    
    valid_fields =['height', 'weight','bmi']

    if sort_by  not in valid_fields:
        raise HTTPException(status_code =400, detail=f'Invalid field select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail="Invalid sort order. Use 'asc' or 'desc'.")
    
    data = load_data()
    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=False if order == 'asc' else True)
    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):

    # load existing data
    data = load_data()

    # check if the patient already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail='Patient already exists')

    # new patient add to the database
    data[patient.id] = patient.model_dump(exclude=['id'])

    # save into the json file
    save_data(data)

    return JSONResponse(status_code=201, content={'message':'patient created successfully'})

@app.put('/update/{patient_id}')
def update_patient(patient_id: str, patient_update: PatientUpdate):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')

    existing_patient = data[patient_id]

    updated_patient = patient_update.model_dump(exclude_unset=True)

    for key, value in updated_patient.items():
        existing_patient[key] = value

    #existing_patient -> pydantic object -> updated bmi and verdict
    existing_patient['id'] = patient_id
    patient_pydantic_obj = Patient(**existing_patient)

    # pydantic object -> dict
    data[patient_id] = patient_pydantic_obj.model_dump(exclude=['id'])

    save_data(data)
    return JSONResponse(status_code=200, content={'message':'Patient updated successfully'})


@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=200, content={'message':'Patient deleted successfully'})