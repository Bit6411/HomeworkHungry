from pydantic import BaseModel, EmailStr, Field

class SchoolAdminUserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    role_name: str

    # Reject request if additional JSON fields are supplied
    model_config = {"extra": "forbid"}

class SchoolAdminUserOut(BaseModel):
    user_id: int
    school_id: int | None
    email: EmailStr
    first_name: str
    last_name: str
    role_name: str
    active: bool

    # Allows reading SQLAlchemy objects 
    model_config = {"from_attributes": True}
