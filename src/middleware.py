from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import time
import logging

logger = logging.getLogger("uvicorn.access")
logger.disabled = True  # Disable FastAPI default Logger


def register_middleware(app: FastAPI):

    @app.middleware("http")
    async def custom_logging(request: Request, call_next):
        start_time = time.time()

        response = await call_next(request)
        processing_time = time.time() - start_time

        message = f"{request.client.host}:{request.client.port} - {request.method} - {request.url.path} - {response.status_code} completed after {processing_time}s"

        # TODO this custom  logger only logs to console. we need to add a file logger
        print(message)
        return response

    # @app.middleware("http")
    # async def authorization(request: Request, call_next):
    #     if not "Authorization" in request.headers:
    #         # raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    #         # NOTE cannot raise Exceptions and return them as responses in middleware. If you raise an exception it wont be returned as a response.
    #         return JSONResponse(
    #             content={
    #                 "message": "Not Authorized",
    #                 "resolution": "Please provide the right credentials to proceed",
    #             },
    #             status_code=status.HTTP_401_UNAUTHORIZED,
    #         )
    #     return await call_next(request)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], # allow all origins
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1" ,"bookly-api-dc03.onrender.com","0.0.0.0"],
    )