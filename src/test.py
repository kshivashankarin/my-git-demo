import asyncio

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from langchain.mcp import MCPAdapter
from fastmcp import Client

from dotenv import load_dotenv

load_dotenv()


async def main():

    # Connect to GitHub MCP server
    async with MCPAdapter(
        Client(
            "https://api.githubcopilot.com/mcp/",
            auth="xxx"
        )
    ) as adapter:

        # Get tools exposed by MCP server
        mcp_tools = await adapter.list_tools()

        print("MCP tools loaded:")
        for tool in mcp_tools:
            print("-", tool.name)


        # Create agent with combined tools
        agent = create_agent(
            model="openai:gpt-5.4",
            tools=mcp_tools,
            checkpointer=InMemorySaver(),
        )

        # Terminal chat loop
        while True:

            user_input = input("User : ")

            if user_input.lower() == "stop":
                break

            thread_config = {
                "configurable": {
                    "thread_id": "1"
                }
            }

            result = await agent.ainvoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": user_input
                        }
                    ]
                },
                config=thread_config,
            )

            filtered_result = result["messages"][-1].content

            print(f"AI : {filtered_result}")


if __name__ == "__main__":
    asyncio.run(main())