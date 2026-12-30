import asyncio

from app.services.open_web_service import search_open_web


async def main():
    domain = "example.com"

    result = await search_open_web(domain)

    print("\n========== OPEN WEB INTELLIGENCE ==========")
    print("Source:", result.source)
    print("Status:", result.status)
    print("Message:", result.message)

    for item in result.evidence:
        print("\nTitle and description:")
        print(item.description)
        print("Source URL:", item.source_url)


if __name__ == "__main__":
    asyncio.run(main())