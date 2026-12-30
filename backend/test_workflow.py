import asyncio
import json

from app.agents.investigation_graph import investigation_graph


async def main():
    initial_state = {
        "url": "https://testsafebrowsing.appspot.com/s/phishing.html"
        #"domain": "example.com",
    }

    result = await investigation_graph.ainvoke(initial_state)

    print("\n========== INVESTIGATION RESULT ==========")

    print("\n--- SOURCE STATUS ---")
    for source in result["source_results"]:
        print(source.source, ":", source.status)

    print("\n--- EVIDENCE COUNT ---")
    print(len(result["evidence"]))

    print("\n--- RISK ASSESSMENT ---")
    print(
        json.dumps(
            result["assessment"].model_dump(),
            indent=2,
        )
    )

    print("\n--- AI REPORT ---")
    print(
        json.dumps(
            result["report"].model_dump(),
            indent=2,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())