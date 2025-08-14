from fastapi import FastAPI , Depends ,status ,HTTPException , File ,UploadFile
from mldcodes import User, UserReagister, UserResponse, Code, CodeResponse
from fastapi.security import OAuth2PasswordRequestForm , OAuth2PasswordBearer 
import crud1
from pydantic import BaseModel
import sqlite3 ,io ,os
from fastapi.responses import StreamingResponse ,FileResponse
from io import BytesIO
app=FastAPI(
    title="MyCodes",
    version= "2"
)

SECRET_KEY = crud1.SECRET_KEY
ALGORITHM = crud1.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = crud1.ACCESS_TOKEN_EXPIRE_MINUTES



oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

@app.get("/")
def roothome():
    return {"project":"mycodes"}

@app.post("/register")
def register(username:str, password:str):
    user = User(username=username , password=password)
    return crud1.creat_user(user)

@app.post("/login")
def loggin(form_data: OAuth2PasswordRequestForm = Depends()):
    user= crud1.get_user(form_data.username)
    if not user or not crud1.verify_password(form_data.password , user[2]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="incorrect")
    token=crud1.create_access_token({"sub": form_data.username})
    return({"access_token": token, "token_type": "bearer"})

@app.get("/protected")
def protect(username:str= Depends(crud1.verify_token)):
    return "you have access"

@app.post("/codes")
async def post_code(code:UploadFile, user = Depends(crud1.verify_token)):
    return await crud1.create_code(code)

@app.get("/codes")
def codesall(user = Depends(crud1.verify_token)):
    return crud1.read_codes()

@app.get("/code")
def code_by_name(name:str , user = Depends(crud1.verify_token)):
    return crud1.read_code(name)

@app.put("/code")
def update_code(id:int ,code:Code, user = Depends(crud1.verify_token)):
    return crud1.updatee_code(id,code)

@app.delete("/code/del/{value}")
def dell(value:str, user = Depends(crud1.verify_token)):
    if value.isdigit():
        return crud1.dell_by_id(int(value))
    else:
        return crud1.dell_by_name(value)
    
@app.get("/code/downland/{id}")
def downland(id: int, user = Depends(crud1.verify_token)):
    return crud1.dowload_code(id)
   