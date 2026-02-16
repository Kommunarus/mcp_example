import asyncio
from fastmcp import Client
from openai import OpenAI

mcp_client = Client('http://localhost:9000/mcp')
llm_client = OpenAI(
   api_key = 'lm-studio',
   base_url = 'http://127.0.0.1:1234/v1'
)

async def call_tool(tool_name: str, arguments: dict):
    async with mcp_client:
        result = await mcp_client.call_tool(tool_name, arguments)
        result_text = next((item.text for item in result.content if item.text), 'Инструмент вернул пустой результат.')
        return result_text


# Получаем все инструменты в формате OpenAI Tool
async def get_tools():
    async with mcp_client:
        tools = await mcp_client.list_tools()
        json_tools = []

        for tool in tools:
            json_tool = {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema,  # MCP уже предоставляет JSON Schema
                }
            }
            json_tools.append(json_tool)

        return json_tools


async def get_llm_answer(query, tools):
    messages = [
        {'role': 'system',
         'content': 'Ты - помощник для управления сотрудниками. Используй предоставленные инструменты для работы с базой данных сотрудников.'},
        {'role': 'user', 'content': query}
    ]

    # Передаем в LLM исходный запрос
    response = llm_client.chat.completions.create(
        model='openai/gpt-oss-20b',
        messages=messages,
        tools=tools,
        tool_choice = 'auto'
    )

    # Если в ответе есть инструменты - итеративно проходимся по ним
    tool_calls = response.choices[0].message.tool_calls
    if tool_calls:
        for tool in tool_calls:
            # вызываем инструмент
            if tool.function.name in ['get_all_employee', ]:
                tool_result = await call_tool(
                    tool_name=tool.function.name,
                    arguments=()
                )
            else:
                tool_result = await call_tool(
                    tool_name=tool.function.name,
                    arguments=eval(tool.function.arguments)
                )

            # Ответ инструмента добавляем в сообщения
            messages.append({
                'role': 'tool',
                'tool_call_id': tool.id,
                'name': tool.function.name,
                'content': tool_result
            })

    response = llm_client.chat.completions.create(
        model='openai/gpt-oss-20b',
        messages=messages
    )

    # возвращем ответ
    return response.choices[0].message.content




async def main():
    # res = await call_tool('get_employee', {'employee_id': 1})
    json_tools = await get_tools()
    query = 'Добавь в БД нового сотрудника. Его данные: Смирнов Николай Викторович, 20 лет, на позицию кассир с зарплатой 10 000.'
    answer = await get_llm_answer(query=query, tools=json_tools)
    print(answer)



if __name__ == "__main__":
    asyncio.run(main())