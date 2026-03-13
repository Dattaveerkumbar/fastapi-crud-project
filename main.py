from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import models
import schemas
from database import engine, SessionLocal, Base

# Set up the password encryption tool
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helper functions for password security
def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# --- API ENDPOINTS ---

# 1. SIGNUP API
@app.post("/signup", response_model=schemas.UserResponse)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = models.User(
        name=user.name, 
        email=user.email, 
        password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# 2. LOGIN API
@app.post("/login")
def login(user_credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.email).first()
    
    if not user:
        raise HTTPException(status_code=403, detail="Invalid Credentials")
    
    if not verify_password(user_credentials.password, user.password):
        raise HTTPException(status_code=403, detail="Invalid Credentials")
    
    return {"message": "Login Successful", "user_id": user.id}

# 3. FORGOT PASSWORD API
@app.put("/forgot-password")
def forgot_password(request: schemas.ForgotPassword, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == request.email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.password = hash_password(request.new_password)
    db.commit()
    
    return {"message": "Password updated successfully"}


# 4. UPDATE NAME API
@app.put("/update-name")
def update_name(request: schemas.UserNameUpdate, db: Session = Depends(get_db)):
    # Find the user by their email
    user = db.query(models.User).filter(models.User.email == request.email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update the name and save to database
    user.name = request.new_name
    db.commit()
    db.refresh(user)
    
    return {"message": "Name updated successfully", "updated_name": user.name}

import random

# Temporary memory to store the PINs for testing
delete_otp_store = {}

# 5. REQUEST DELETE PIN API
@app.post("/request-delete-pin")
def request_delete_pin(request: schemas.DeletePinRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == request.email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate a random 4-digit PIN
    pin = str(random.randint(1000, 9999))
    
    # Store the PIN in our temporary memory dictionary
    delete_otp_store[request.email] = pin
    
    # SIMULATE SENDING EMAIL (Prints to your VS Code Terminal)
    print(f"\n{'='*40}")
    print(f"📧 EMAIL SIMULATION for {request.email}")
    print(f"Your account deletion PIN is: {pin}")
    print(f"{'='*40}\n")
    
    return {"message": "PIN generated. Please check your VS Code terminal for the PIN."}

# 6. CONFIRM DELETE API
@app.delete("/confirm-delete-user")
def confirm_delete_user(request: schemas.DeleteUserConfirm, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == request.email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if the PIN exists and matches what the user typed
    expected_pin = delete_otp_store.get(request.email)
    
    if not expected_pin or expected_pin != request.pin:
        raise HTTPException(status_code=400, detail="Invalid or Expired PIN")
    
    # If the PIN is correct, delete the user
    db.delete(user)
    db.commit()
    
    # Remove the PIN from memory so it can't be used again
    del delete_otp_store[request.email]
    
    return {"message": "PIN verified. User deleted successfully."}