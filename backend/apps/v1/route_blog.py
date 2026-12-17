from typing import Optional

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from jose import JWTError, jwt
from pydantic import ValidationError
from sqlalchemy.orm import Session

from core.config import settings
from db.repository.blog import create_new_blog, list_blogs, retreive_blog
from db.repository.login import get_user_by_email
from db.session import get_db
from schemas.blog import CreateBlog


templates = Jinja2Templates(directory="templates")
router = APIRouter()


def get_user_from_cookie(request: Request, db: Session):
    raw_token = request.cookies.get("access_token")
    if not raw_token:
        return None

    token = raw_token.removeprefix("Bearer ").strip()
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email = payload.get("sub")
        if not email:
            return None
    except JWTError:
        return None

    return get_user_by_email(email=email, db=db)


@router.get("/")
def home(
    request: Request,
    alert: Optional[str] = None,
    db: Session = Depends(get_db),
):
    blogs = list_blogs(db=db)
    current_user = get_user_from_cookie(request=request, db=db)
    context = {"blogs": blogs, "alert": alert, "current_user": current_user}
    return templates.TemplateResponse(
        name="blogs/home.html",
        request=request,
        context=context,
    )

@router.get("/app/blog/create", name="create-blog-page")
def create_blog_page(request: Request):
    return templates.TemplateResponse(
        name="blogs/create.html",
        request=request,
        context={"errors": [], "title": "", "content": ""},
    )


@router.post("/app/blog/create", name="create-blog-form")
def submit_create_blog(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        blog = CreateBlog(title=title, slug=title, content=content)
        create_new_blog(blog=blog, db=db)
    except ValidationError as error:
        errors = [
            f"{item.get('loc', ['field'])[0]}: {item.get('msg', 'Invalid value')}"
            for item in error.errors()
        ]
        return templates.TemplateResponse(
            name="blogs/create.html",
            request=request,
            context={"errors": errors, "title": title, "content": content},
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    return RedirectResponse(
        url="/?alert=Blog%20created%20successfully",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/app/blog/edit/{id}", name="create-blog-page")
def edit_blog_page(request: Request, id:int, db: Session = Depends(get_db)):
    return templates.TemplateResponse(
        name="blogs/edit.html",
        request=request,
        context={"errors": [], "title": "", "content": ""},
    )

@router.get("/app/blog/{id}")
def blog_details(request: Request, id:int, db: Session = Depends(get_db)):
    blog = retreive_blog(db=db , id=id)
    context = {"blog": blog}
    return templates.TemplateResponse(
        name="blogs/detail.html",
        request=request,
        context=context,
    )


@router.post("/app/blog")
def create_blog(request: Request, db: Session = Depends(get_db)):
    blog = create_new_blog(blog= blog ,db=db)
    return templates.TemplateResponse(
        name="blogs/create.html",
        request=request,
    )



