from mcp_example.mcp_client import *
# import asyncio

async def main():
    json_tools = await get_tools()

    while True:
        query = input('Вы: ')
        if query.lower() in ('exit', 'выход'):
            break

        answer = await get_llm_answer(query=query, tools=json_tools)
        print(answer)


if __name__ == '__main__':
    asyncio.run(main())