from langchain.agents import create_agent
from fastmcp.client import Client
from langchain.mcp import MCPAdapter

from dotenv import load_dotenv
import asyncio


load_dotenv()

async def main():

    async with MCPAdapter(Client("https://api.githubcopilot.com/mcp/", auth="xxx")) as adapter:
        tools = await adapter.list_tools()

        print(tools)

        agent = create_agent("openai:gpt-4.1", tools)

        result =  await agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user", 
                        "content": "list down all my repositories."
                        }
                    ]
                }
            )


        print('---------------------------------------------------')
        final_answer = result["messages"][-1].content

        print(final_answer)


if __name__ == "__main__":
    asyncio.run(main())