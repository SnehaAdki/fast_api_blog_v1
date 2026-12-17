import json

from fastapi import APIRouter, Request , Depends
from fastapi.templating import Jinja2Templates
from fastapi import responses, status, Form

from sqlalchemy.orm import Session
from schemas.user import UserCreate
from db.session import get_db
from db.repository.user import create_new_user
from pydantic.error_wrappers import ValidationError
from apis.v1.route_login import authenticate_user
from core.security import create_acess_token

templates = Jinja2Templates(directory="templates")
router = APIRouter()

@router.get("/register")
def register(request: Request):
    return templates.TemplateResponse(name="auth/register.html" , request= request)

@router.post("/register")
def resgister(request: Request , email : str = Form(...), password : str = Form(...), db : Session = Depends(get_db)):
    errors = []
    try:
        user = UserCreate(email=email, password=password)
        create_new_user(user=user, db=db)
        return responses.RedirectResponse(
            url="/?alert=Successfully%20Registered",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    except ValidationError as e:
        errors = [
            f"{item.get('loc', ['field'])[0]}: {item.get('msg', 'Invalid value')}"
            for item in json.loads(e.json())
        ]
        return templates.TemplateResponse(
            name="auth/register.html",
            request=request,
            context={"errors": errors, "email": email},
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

@router.get("/login")
def login(request: Request):
    return templates.TemplateResponse(name="auth/login.html" , request= request)


@router.post("/login")
def login(request: Request , email : str = Form(...), password : str = Form(...), db : Session = Depends(get_db)):
    errors = []
    user = authenticate_user(email= email , password= password , db =db)
    if not user :
        errors.append("Incorrect email or apssword ")
        return templates.TemplateResponse( name = "auth/login.html",request=request, context={"errors": errors} ) 

    access_token = create_acess_token(data= {"sub" : email})
    response = responses.RedirectResponse(
                url="/?alert=Successfully Logged In",
                status_code=status.HTTP_302_FOUND,
            )
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        max_age=1800,
        httponly=True,
        secure=False,
        samesite="lax",
        path="/",
    )
    return response


@router.post("/logout", name="logout")
async def logout(request: Request):
    response = responses.RedirectResponse(
        url=request.url_for("login"),
        status_code=303,
    )

    # Remove the authentication cookie from the browser.
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=True,
        samesite="lax",
        path="/",
    )

    return response