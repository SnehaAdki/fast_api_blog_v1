from pydantic import BaseModel, model_validator, ConfigDict
from typing import Optional
from datetime import datetime

class CreateBlog(BaseModel):
    title : str
    slug : str
    content : Optional[str] = None

    @model_validator(mode='before')
    def generate_slug(cls ,values):

        if 'title' in values : 
            print(values)
            values['slug'] = values.get('title').replace(" ","-").lower()
        return values

class UpdateBlog(CreateBlog):
    pass

class ShowBlog(BaseModel):
    title : str
    content : Optional[str]
    created_at : datetime

    class Config():
        orm_mode = True
    #model_config = ConfigDict(from_attributes=True)