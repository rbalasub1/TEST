# Create server parameters for stdio connection
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
#from langchain.agents import AgentExecutor, create_react_agent
#from langchain_openai import ChatOpenAI
import asyncio
import langchain

#moodel = ChatOpenAI(model="gpt-4o")
import os
from dotenv import load_dotenv
load_dotenv()

from langchain_ibm import WatsonxLLM, ChatWatsonx

langchain.debug="True"

parameters = {
    "max_new_tokens": 100,
    "min_new_tokens": 1,
    "temperature": 0.5,
}

# WATSONX_API_KEY = os.getenv('WATSONX_API_KEY')
# WATSONX_SERVICE_URL = os.getenv('WATSONX_SERVICE_URL')
# WATSONX_PROJECT_ID = os.getenv('WATSONX_PROJECT_ID')
# os.environ["WATSONX_APIKEY"] = WATSONX_API_KEY

# print(WATSONX_SERVICE_URL)


# watsonx_llm = ChatWatsonx(
#     model_id="openai/gpt-oss-120b",
#     url=WATSONX_SERVICE_URL,
#     project_id=WATSONX_PROJECT_ID ,
#     params=parameters,
# )

from langchain_groq import ChatGroq

groq_llm = ChatGroq(model_name="openai/gpt-oss-120b")

print(groq_llm.invoke("Who is man's best friend?"))

from mcp.client.streamable_http import streamablehttp_client

math_server_url = "http://localhost:8000/mcp"

from pydantic import BaseModel

class Item(BaseModel):
    name: str
    description: str

from typing import List

class Items(BaseModel):
    items: List[Item]

async def main():
    async with streamablehttp_client(math_server_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await session.list_tools()
            print("\n/////////////////tools//////////////////")
            for tool in response.tools:
                print(tool)
            # Get tools
            tools = await load_mcp_tools(session)
            agent = create_react_agent(model=groq_llm, tools=tools)
            #response = agent.ainvoke( {"messages": [{"role": "user", "content": "Get me the details of all item with id 1 in  json format. Don't include any other text apart from the required info"}]}



            #agent_response = await agent.ainvoke({"messages": "Store the Item with name as Bala and description as Student"})
      
            #print(agent_response["messages"][-1].content)
            agent_response = await agent.ainvoke({"messages": "Get me the details of all item with id 1 in  json format. Don't include any other text apart from the required info"})
            return response



server_params = StdioServerParameters(
    command="python",
    # Make sure to update to the full absolute path to your math_server.py file
    args=["/Users/balasubramaniradhakrishnan/AI/MCP/server.py"],
)



async def run_agent():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # Get tools
            tools = await load_mcp_tools(session)

            # Create and run the agent
            agent = create_react_agent(groq_llm, tools)
#            agent_response = await agent.ainvoke({"messages": "what's the value of 3 + 5   ?"})
            agent_response = await agent.ainvoke({"messages": "Get me the configuratins of app?"})
            return agent_response

# Run the async function
import  json

if __name__ == "__main__":
    result = asyncio.run(main())
    print(result)
    out = result.messages[-1].content
    print(out)
    #print("\n\n")
    #print(items_list)
    #items_list_parsed = json.loads(items_list)

    #print(items_list_parsed)
    #items_dict  = { k:v   for d in items_list_parsed for k,v in d.items()}
    #print(items_dict)
    
    
    # items_dict_parsed = json.loads(items_dict)

    




