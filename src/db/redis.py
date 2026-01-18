from redis.asyncio import Redis, from_url

from src.config import Config

JTI_EXPIRY_SECONDS = 60 * 60 # 1 hour
# token_blocklist = Redis(
#     host=Config.REDIS_HOST,
#     port=Config.REDIS_PORT,
#     db=0
# )
token_blocklist = from_url(Config.REDIS_URL)

async def add_jti_to_blocklist(jti:str) -> None:
    await token_blocklist.set(
        name=jti,
        value="",
        ex=JTI_EXPIRY_SECONDS
    )

async def token_in_blocklist(jti:str) -> bool:
    jti = await token_blocklist.get(jti)
    return jti is not None