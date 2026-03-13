from pydantic import BaseModel, EmailStr

# For Signup
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

# For Login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# For Forgot Password
class ForgotPassword(BaseModel):
    email: EmailStr
    new_password: str
# What we need to update the name
class UserNameUpdate(BaseModel):
    email: EmailStr
    new_name: str
# For the Response (Hide the password from the user)
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    class Config:
        from_attributes = True

        # What we need to trigger the delete email
class DeletePinRequest(BaseModel):
    email: EmailStr

# What we need to actually delete the user
class DeleteUserConfirm(BaseModel):
    email: EmailStr
    pin: str