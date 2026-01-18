from fastapi import APIRouter,Depends, status, BackgroundTasks
from fastapi.exceptions import HTTPException
from .schemas import UserCreateModel, UserModel, UserLoginModel, UserBooksModel, EmailModel, PasswordResetRequestModel, PasswordResetConfirmModel
from .service import UserService
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .utils import create_access_token, decode_token,verify_password, create_url_safe_token, decode_url_safe_token
from fastapi.responses import JSONResponse
from .dependencies import RefreshTokenBearer, AccessTokenBearer, get_current_user, RoleChecker
from src.db.redis import add_jti_to_blocklist
from .enums import Role
from src.errors import InvalidToken, RevokedToken, RefreshTokenRequired, AccessTokenRequired, InsufficientPermission, UserAlreadyExists, UserNotFound
from src.mail import create_message, mail
from fastapi import APIRouter, Depends, status, BackgroundTasks
from src.celery_tasks import send_email

auth_router = APIRouter()
user_service = UserService()
role_checker = RoleChecker(allowed_roles=[Role.ADMIN.value, Role.USER.value])
session = get_session()

@auth_router.post('/send_mail')
async def send_mail(emails: EmailModel):
    emails = emails.addresses
    html = "<h1>Welcome to the app</h1>"
    subject = "Welcome to the app"
    # message = create_message(recipients=emails, subject="Welcome", body=html)
    # await mail.send_message(message)
    send_email.delay(emails, subject, html)
    return {"message": "Email sent successfully"} # JSONResponse(content={"message": "Email sent successfully"})
    # return JSONResponse(content={"message": "Email sent successfully"})

@auth_router.post('/signup') #response_model=UserModel
async def create_user_account(user_data: UserCreateModel, bg_tasks: BackgroundTasks, session: AsyncSession = Depends(get_session)):
    email = user_data.email
    user_exists = await user_service.user_exists(email, session)
    if user_exists:
        raise UserAlreadyExists()
    
    new_user = await user_service.create_user(user_data, session)
    token = create_url_safe_token(data={'email': email})
    link = f"{Config.DOMAIN}/api/v1/auth/verify/{token}"
    html_message = f"""
    <h1> Verify your email </h1>

    <p> Please click this <a href="{link}">link</a> to verify your email</p>

    """
    #message = create_message(recipients=[email], subject="Verify your email", body=html_message)
    #await mail.send_message(message)
    #bg_tasks.add_task(mail.send_message, message) # basic FastAPI background task, which runs in a separate thread. Can put a lot of load on server.
    send_email.delay([email], "Verify your email", html_message) # now using celery to send email
    return {
        'message': 'Account created successfully. Please check email to verify your account',
        'user': new_user,
    } #new_user

@auth_router.get('/verify/{token}')
async def verify_email(token: str, session: AsyncSession = Depends(get_session)):
    payload = decode_url_safe_token(token)
    if payload:
        email = payload.get('email')
        user = await user_service.get_user_by_email(email, session)
        if not user:
            raise UserNotFound()

        await user_service.update_user(user, {'is_verified': True}, session)
        return JSONResponse(content={
            'message': 'Email verified successfully',
            'user': user,
        })
        
    return JSONResponse(content={
        'message': 'Invalid or epired token',
    }, status_code=status.HTTP_400_BAD_REQUEST)
    #raise InvalidToken()

@auth_router.post('/login', response_model=UserLoginModel)
async def login_user(login_data: UserLoginModel, session: AsyncSession = Depends(get_session)):
    from .utils import REFRESH_TOKEN_EXPIRE_SECONDS
    email = login_data.email
    password = login_data.password
    user = await user_service.get_user_by_email(email, session)
    if user:
        password_valid = verify_password(password, user.password_hash)
        if password_valid:
            access_token = create_access_token(user_data={
                'email': user.email,
                'user_uid': str(user.uid),
                'role': user.role,
            })
            refresh_token = create_access_token(
                user_data={
                    'email': user.email,
                    'user_uid': str(user.uid),
                },
                refresh=True,
                expiry=REFRESH_TOKEN_EXPIRE_SECONDS
            )
            return JSONResponse(content={
                'message': 'Login successful',
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'email': user.email,
                    'uid': str(user.uid),
                }
            })

    raise InvalidCredentials()

@auth_router.get('/refresh_token')
async def get_new_access_token(token_details:dict= Depends(RefreshTokenBearer())):
    expiry_timestamp = token_details['exp']

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(
            user_data=token_details['user'],
        )
        return JSONResponse(content={
            'access_token': new_access_token,
        })
    raise InvalidToken()

@auth_router.get('/me', response_model=UserBooksModel)
async def get_current_user(user = Depends(get_current_user), _:bool=Depends(role_checker)):
    return user


@auth_router.get('/logout')
async def revoke_token(token_details:dict=Depends(AccessTokenBearer())):
    jti = token_details['jti']
    await add_jti_to_blocklist(jti)
    return JSONResponse(
        content={
            'message': 'Logged out successfully',
        },
        status_code=status.HTTP_200_OK
        )

@auth_router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel):
    email = email_data.email

    token = create_url_safe_token({"email": email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/password-reset-confirm/{token}"

    html_message = f"""
    <h1>Reset Your Password</h1>
    <p>Please click this <a href="{link}">link</a> to Reset Your Password</p>
    """
    subject = "Reset Your Password"

    send_email.delay([email], subject, html_message)
    return JSONResponse(
        content={
            "message": "Please check your email for instructions to reset your password",
        },
        status_code=status.HTTP_200_OK,
    )


@auth_router.post("/password-reset-confirm/{token}")
async def reset_account_password(
    token: str,
    passwords: PasswordResetConfirmModel,
    session: AsyncSession = Depends(get_session),
):
    new_password = passwords.new_password
    confirm_password = passwords.confirm_new_password

    if new_password != confirm_password:
        raise HTTPException(
            detail="Passwords do not match", status_code=status.HTTP_400_BAD_REQUEST
        )

    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email, session)

        if not user:
            raise UserNotFound()

        passwd_hash = generate_passwd_hash(new_password)
        await user_service.update_user(user, {"password_hash": passwd_hash}, session)

        return JSONResponse(
            content={"message": "Password reset Successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during password reset."},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )