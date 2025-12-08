import asyncio


async def delay(delay_seconds: int):
    print(f"Waiting {delay_seconds} seconds.")
    await asyncio.sleep(delay_seconds)
    print("Sleep is done.")
