import sqlite3 , io ,os
from fastapi import FastAPI , HTTPException ,status ,Depends ,File ,UploadFile
from mldcodes import Code ,User ,UserReagister ,UserResponse ,CodeResponse
import hashlib
from fastapi.security import OAuth2AuthorizationCodeBearer , OAuth2PasswordRequestForm, OAuth2PasswordBearer 
from jose import jwt , JWTError ,ExpiredSignatureError
from fastapi.responses import StreamingResponse
from passlib.context import CryptContext
from datetime import datetime , timedelta , timezone
from typing import Optional
import mycodesdb

SECRET_KEY = "supersecretkeymycodes"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 300

conn=sqlite3.connect("codes.db")
cursor=conn.cursor()

pwd_context=CryptContext(schemes=["bcrypt"], deprecated="auto")


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def get_hashed_password(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data:dict , expire_minuts:int=ACCESS_TOKEN_EXPIRE_MINUTES):
    to_encode=data.copy()
    expire=datetime.now(timezone.utc)+timedelta(minutes=expire_minuts)
    to_encode.update({"exp":expire})
    encoded_jwt=jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encoded_jwt

def get_user(username:str):
    conn = sqlite3.connect("codes.db")
    cursor = conn.cursor()
    user=cursor.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    return user

def verify_token(token:str=Depends(oauth2_scheme)):
    try:
        payload=jwt.decode(token , SECRET_KEY ,algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise HTTPException(status_code=401,detail="token muddati tugagan")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token")
    
def creat_user(user: User):
    hashed_password=get_hashed_password(user.password)
    conn = sqlite3.connect("codes.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username,password) VALUES(?,?)",(user.username,hashed_password))
    conn.commit()
    conn.close
    return "user qoshildi,registered"

def read_users():
    conn1=cursor.execute("SELECT * FROM users")
    rows=conn1.fetchall()
    return {"users":[{"id":row[0] , "username":row[1],"login_at":row[2]} for row in rows]}

async def create_code(code:UploadFile =File(...))->dict:
    file_data = await code.read()
    name=code.filename
    content_type =code.content_type
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    cursor.execute("INSERT INTO codes (name,code) VALUES(?,?)",(name , file_data))
    conn.commit()
    return {"code qoshildi":"true", "content":content_type}

def dowload_code(code_id:int):
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    rw=cursor.execute("SELECT name ,code FROM codes WHERE id=?",(code_id,)).fetchone()
    if rw is None:
        raise HTTPException(status_code=404 , detail="code mavjut emas")
    return {"code":rw[1],"name":rw[0],"to encode":"https://www.freeformatter.com"}

def read_codes():
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    rd_cds=cursor.execute("SELECT * FROM codes")
    rows=rd_cds.fetchall()
    return {"codes":[{"id":row[0] , "name":row[1],"posted_at":row[3]} for row in rows]}

def read_code(name:str):
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    row=cursor.execute("SELECT * FROM codes WHERE name=?",(name,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404,detail="code mavjud emas")
    return {"id":row[0] ,"name":row[1], "code":row[2]}
    
def updatee_code(id:int ,code:Code):
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    find=cursor.execute("SELECT * FROM codes WHERE id=?",( id,))
    fs=find.fetchone()
    if fs is None:
        raise HTTPException(status_code=404,detail="code mavjud emas")
    cursor.execute("UPDATE codes SET name=? , code=? WHERE id=?", (code.name,code.code,id))
    conn.commit()
    return "code yangilandi"


def dell_by_id(id:int):
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    find=cursor.execute("SELECT * FROM codes WHERE id=?",(id,))
    fs=find.fetchone()
    if fs is None:
        raise HTTPException(status_code=404,detail="code mavjud emas")
    cursor.execute("DELETE FROM codes WHERE  id=?",(id,))
    conn.commit()
    return "code ochirildi"


def dell_by_name(name:str):
    conn=sqlite3.connect("codes.db")
    cursor=conn.cursor()
    find=cursor.execute("SELECT * FROM codes WHERE name=?",(name,))
    fs=find.fetchone()
    if fs is None:
        raise HTTPException(status_code=404,detail="code mavjud emas")
    cursor.execute("DELETE FROM codes WHERE  name=?",(name,))
    conn.commit()
    return "code ochirildi"

