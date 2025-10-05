from fastapi import FastAPI,Path, HTTPException, Query
import json
from fastapi.responses import JSONResponse
from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field, computed_field

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description='Id of the patient', examples=['P001'])]
    name: Annotated[str, Field(..., description='Name of the patient')]
    city: Annotated[str, Field(..., description='City of the patient')]
    age: Annotated[int, Field(...,gt=0, lt=120, description='Age of the patient')]
    gender: Annotated[Literal['male', 'female','other'], Field(..., description='Gender of the patient')]
    height: Annotated[float, Field(...,gt=0, description='Height of patient in mtrs')]
    weight: Annotated[float, Field(...,gt=0, description='Weight of patient in kgs')]

    @computed_field
    @property
    def bmi(self) -> float:
     bmi = round(self.weight/(self.height**2),2)
     return bmi

    @computed_field
    @property
    def verdict(self) -> str:
        if(self.bmi < 18.5):
            return 'Underweight'
        
        elif self.bmi < 25:
            return 'Normal'
    
        elif self.bmi < 30:
            return 'Overweight'
    
        elif self.bmi > 30:
            return 'Obese'

class UpdatePatient(BaseModel):
    name: Annotated[Optional[str], Field(default=None, description='Name of the patient')]
    city: Annotated[Optional[str], Field(default=None, description='City of the patient')]
    age: Annotated[Optional[int], Field(default=None,gt=0, lt=120, description='Age of the patient')]
    gender: Annotated[Optional[Literal['male', 'female','other']], Field(default=None, description='Gender of the patient')]
    height: Annotated[Optional[float], Field(default=None,gt=0, description='Height of patient in mtrs')]
    weight: Annotated[Optional[float], Field(default=None,gt=0, description='Weight of patient in kgs')]


def load_data():
    with open ('patients.json', 'r') as f:
        data = json.load(f)
    
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
       json.dump(data, f) #-> data input le rahe in file 'f kai andar


@app.get("/")
def greet():
    return {'message' : 'hello world!'}

@app.get("/about")
def about_us():
    return {'message' : 'HI!!! My name is Abdullah Khan. I am a btech Student.'}


@app.get("/view")
def view():
    data= load_data()
    return data

@app.get("/patient/{id}")
def view_patient(id: str = Path(..., description='Patient Id in Data', example="P001")):
    data =  load_data()
    if id in data:
        return data[id]
    raise HTTPException(status_code=404, detail='Patient Not Found')

@app.get('/sort')
def sort_patient(sort_by: str = Query(..., description='sorted on the basis of height, weight, bmi'), order:str = Query('asc', description='sorting in asc or desc order')):

    valid_fields = ['height', 'bmi', 'weight']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail= f'invalid field, select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='invalid order, select asc or desc')
    
    data = load_data()

    sort_order = True if order == 'desc' else False

    sorted_data = sorted(data.values(), key = lambda x:x.get(sort_by, 0), reverse = sort_order)

    return sorted_data

@app.post('/create')
def create_patient(patient: Patient):

    #load existing data
    data = load_data()

    if patient.id in data:
        raise HTTPException (status_code= 400, detail='Patient already exist')
    
    #new patient add to database
    data[patient.id] = patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201, content='Patient created succesfully')


@app.put('/edit/{patient_id}')
def updated_patient(patient_id:str, patient_update:UpdatePatient):
    # loading data
    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Not a valid patient')
    
    # existing_patient_info isme we will store the existing data
    existing_patient_info = data[patient_id] 

    # Now, we will convert the json into dictionary
    updated_patient_info = patient_update.model_dump(exclude_unset = True)

    # will loop in the items that are changed and stored
    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    # Now we have to write the code to change the computed fields

    # Writing this sinze the new class doesnt have id variable in it so it should have the patient_id.
    existing_patient_info['id'] = patient_id 

    # Converting into pydantic object
    patient_pydantic_object = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_object.model_dump(exclude='id')

    # Adding the dict to data
    data[patient_id] = existing_patient_info

    save_data(data)
    return JSONResponse(status_code=200, content = {'message':'patient updated'})


@app.delete('/delete/{patient_id}')
def deleted_patient(patient_id:str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Not a valid patient')
    del data[patient_id]

    save_data(data)
    return JSONResponse(status_code=200, content = {'message':'patient deleted'})
    