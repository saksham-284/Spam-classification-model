import pickle 
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler,Limiter
from slowapi.middleware import SlowAPIMiddleware
from fastapi import FastAPI,HTTPException,Request
from pydantic import BaseModel,Field,StrictStr,field_validator
with open("spam_model.pkl","rb") as f:
    model=pickle.load(f)
app=FastAPI()
limiter=Limiter(key_func=get_remote_address)

app.state.limiter=limiter 
app.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
class email(BaseModel):
    emails:StrictStr=Field(...,description="please enter email",max_length=500)
    @field_validator("emails")
    @classmethod
    def validate(cls,value):
        value=value.strip()
        if not value:
            raise ValueError("message cannot be empty")
        if not any(char.isalpha() for char in value):
            raise ValueError("email must contain alphabetic characters")
        if len(value.split())<2:
            raise ValueError("message must contain atleast 2-3 words")
        return value
@app.post("/emails")
@limiter.limit("20/minute")
def classify(request:Request,data:email):
    pred=model.predict([data.emails])
    if pred[0]==1:
        result="spam email"
    else:
        result="not a spam email"
    return {"prediction":result}

