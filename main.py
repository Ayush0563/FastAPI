from fastapi import FastAPI, HTTPException, Path, Query
import json

app = FastAPI()

def load_data():
    with open('patients.json', 'r') as f:
        data= json.load(f)
    return data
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