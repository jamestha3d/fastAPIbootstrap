from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials
from fastapi import Request, status, Depends
from .utils import decode_token
from fastapi.exceptions import HTTPException
from src.db.redis import token_in_blocklist
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from src.auth.service import UserService
from typing import List, Any
from src.db.models import User
user_service = UserService()
from src.errors import InvalidToken, RevokedToken, RefreshTokenRequired, AccessTokenRequired, InsufficientPermission, AccountNotVerified

class TokenBearer(HTTPBearer):
    def __init__(self, auto_error:bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        credentials = await super().__call__(request)

        token = credentials.credentials

        token_data = await self.get_valid_token(token)

        # if not self.token_valid(token):
        #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Invalid or expired token')

        # if token_data.get('refresh'):
        #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Please provide a valid access token')
        # self.verify_token(token_data)
        return token_data

    def token_valid(self, token:str) -> bool:
        token_data = decode_token(token)

        return token_data is not None

    def token_data_valid(self, token_data:str) -> bool:
        return token_data is not None

    def get_token_data(self, token:str) -> dict:
        token_data = decode_token(token)
        return token_data

    async def get_valid_token(self, token:str) -> dict:
        token_data = self.get_token_data(token)
        if not self.token_data_valid(token_data):
            raise InvalidToken()
            # raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail={
            #     'error': 'Invalid or expired token',
            #     'resolution': 'Please login again to get a new token'
            # })

        if await token_in_blocklist(token_data['jti']):
            raise InvalidToken()

        self.verify_token(token_data)
        return token_data

    def verify_token(self, token_data:dict) -> None:
        raise NotImplementedError('Subclasses must implement this method')

class AccessTokenBearer(TokenBearer):
    def verify_token(self, token_data:dict) -> None:
        if token_data and token_data.get('refresh'):
            raise AccessTokenRequired()

class RefreshTokenBearer(TokenBearer):
    def verify_token(self, token_data:dict) -> None:
        if token_data and not token_data.get('refresh'):
            raise RefreshTokenRequired()
# you can use as many dependencies as long as the functions are used within a route
async def get_current_user(token_details:dict=Depends(AccessTokenBearer()), session: AsyncSession = Depends(get_session)):
    user_email = token_details['user']['email']
    user = await user_service.get_user_by_email(user_email, session)
    return user


class RoleChecker:
    def __init__(self, allowed_roles:list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> Any:
        if not current_user.is_verified:
            raise AccountNotVerified()
        if current_user.role in self.allowed_roles:
            return True
        raise InsufficientPermission()
        #raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='You are not authorized to access this resource')