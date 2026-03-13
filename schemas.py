from pydantic import BaseModel, ConfigDict, EmailStr, Field, BeforeValidator
from typing import Optional, Annotated
from datetime import date

# Optional[str] is equivalent to str | None
def strip_string(value: Optional[str]) -> Optional[str]:
    # If value is not supplied (None), return None. Otherwise return trimmed value
    if value is None:
        return None
    return value.strip()

# Fields with these types will have their values stripped, then validated
StrippedStr = Annotated[str, BeforeValidator(strip_string)]  
StrippedEmailStr = Annotated[EmailStr, BeforeValidator(strip_string)]

class StrictRequestSchema(BaseModel):
    """
    Base schema for incoming API request bodies.

    - Forbids unexpected fields (extra="forbid") to enforce strict input validation.
    - Prevents clients from sending undeclared or malicious fields.
    - Intended for Create/Update request schemas.
    """
    
    # Reject request if additional JSON fields are supplied
    model_config = ConfigDict(extra="forbid")

class ORMResponseSchema(BaseModel):
    """
    Base schema for API responses generated from ORM models.

    - Enables attribute-based validation (from_attributes=True).
    - Allows direct serialization of SQLAlchemy model instances.
    - Intended for response schemas returned to clients.
    """

    # Allows reading SQLAlchemy objects
    model_config = ConfigDict(from_attributes=True)

class UserSetActive(StrictRequestSchema):
    """Request schema for website administrators approving or rejecting a school administrator."""

    active: bool

class UserSetActiveOut(ORMResponseSchema):
    """Response schema for website administrators approving or rejecting a school administrator."""

    detail: str
    user_id: int
    active: bool

class ClassCreate(StrictRequestSchema):
    """Request schema for school administrators creating a class."""
    
    class_name: StrippedStr = Field(min_length=1, max_length=100)
    class_code: StrippedStr = Field(min_length=1, max_length=20)    

class ClassOut(ORMResponseSchema):
    """Response schema for school administrators creating a class."""  

    school_id: int
    class_id: int | None
    created_by_id: int
    invite_code: str | None
    class_code: str
    class_name: str

class SchoolAdminUserCreate(StrictRequestSchema):
    """Request schema for school administrators creating a user."""

    email: StrippedEmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name: StrippedStr = Field(min_length=1, max_length=50)
    last_name: StrippedStr = Field(min_length=1, max_length=50)
    role_name: str

class SchoolAdminUserOut(ORMResponseSchema):
    """Response schema for school administrators creating a user."""
 
    user_id: int
    school_id: int | None
    email: EmailStr
    first_name: str
    last_name: str
    role_name: str
    active: bool

class UserSummary(ORMResponseSchema):
    """Lightweight teacher/student identity fields returned with related resources (e.g., homework.created_by)."""
    
    user_id: int
    first_name: str
    last_name: str

class ClassSummary(ORMResponseSchema):
    """Lightweight class fields returned with related resources (e.g., homework class details)."""

    class_id: int
    class_name: str
    class_code: str

class FileSummary(ORMResponseSchema):
    """Fields returned describing file uploads (e.g., teacher attachments, user file submissions)."""
 
    file_uuid: str
    original_filename: str
    mime_type: str
    size_bytes: int
    uploaded_by: UserSummary
    uploaded_at: float

class HomeworkCreate(StrictRequestSchema):
    """Request schema for teachers creating a homework."""

    class_id: int
    # created_by_id set by backend
    title: StrippedStr = Field(min_length=1, max_length=100)
    description: StrippedStr = Field(min_length=1, max_length=3000)
    # no set_date as frontend could manipulate this, backend should set to present
    due_date: date

class HomeworkOut(ORMResponseSchema):
    """Response schema for teachers creating a homework."""
    
    homework_id: int
    class_id: int
    created_by: UserSummary
    title: str
    description: str
    set_date: date
    due_date: date

class HomeworkSummaryOut(ORMResponseSchema):
    """Base response schema containing fundamental summarised homework data."""

    homework_id: int
    class_summary: ClassSummary
    created_by: UserSummary
    title: str
    set_date: date
    due_date: date
    days_remaining: int

class TeacherHomeworkSummaryOut(HomeworkSummaryOut):
    """Response schema inherited from HomeworkSummaryOut that displays a list of homeworks summarised for teachers."""

    pass

class StudentHomeworkSummaryOut(HomeworkSummaryOut):
    """Response schema inherited from HomeworkSummaryOut that displays a list of homeworks summarised for students."""

    submitted: bool

# Need to create TeacherHomeworkDetailOut

class StudentHomeworkDetailOut(HomeworkSummaryOut):
    description: str
    teacher_attachments: list[FileSummary]

# No HomeworkFileCreate request schema needed.

class HomeworkFileOut(ORMResponseSchema):
    """Response schema for teachers uploading a homework file."""

    file_uuid: str
    homework_id: int
    original_filename: str
    mime_type: str
    size_bytes: int
    uploaded_by: UserSummary
    uploaded_at: float

# No HomeworkSubmissionCreate request schema needed.

class HomeworkSubmissionOut(ORMResponseSchema):
    """Response schema for students submitting a homework."""

    submission_id: int
    homework_id: int
    submission_text: str | None
    submitted_at: float
    files: list[FileSummary] = []