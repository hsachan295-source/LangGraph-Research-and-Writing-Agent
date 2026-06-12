from langgraph.graph import StateGraph,START,END
from langchain_mistralai.chat_models import ChatMistralAI
from tavily import TavilyClient
from langchain_core.tools import tool
from typing_extensions import Annotated,TypedDict
from langchain.messages import AnyMessage,SystemMessage,HumanMessage
import operator

from  dotenv import load_dotenv
import os

load_dotenv()

model = ChatMistralAI(
  model="mistral-small-latest",
  api_key = os.getenv("MISTRAL_API_KEY")
)

@tool
def get_information(query:str) -> str:
  """Use thi  tool for latest information from the internet
  Args: 
      query (str): The query to search for

  Returns: 
         str:the search results
  """
  client = TavilyClient(api_key=os.getenv("tvly_API_KEY"))
  response = client.search(query)
  return str(response)


tools = [get_information]
tools_dict = {tool.name : tool for tool in tools}

model_with_tools = model.bind_tools(tools)

class State(TypedDict): #ek node dushre node data jae ga list formate rahe ga
  messages: Annotated[list[AnyMessage],operator.add] #state data ek node se dushre node le jana


def write_article_node(state:State):
  """Write an article based on the message in the state
  Args:
    state (State): The state containing the messages
    
  Retturns:
        str: The written article
  """
  response = model.invoke(state["messages"])

  return {"messages": [response]}

def review_article_nodes(state:State):
  """Review the article based on the messages in the state
     Use the tools if necessary to get more information
     Mandatory: if You find that article needs changes,provide feedback on what changes are needed and  call the tools to get more information.
  Args:
     state (state): The state containing the messages
     
  Returns:
        str: The review of the article"""
  
  response = model.invoke( 

   [SystemMessage(content="You are helpful assistant that reviews articles and provide feedback."
    "You can use tools to get information from the internet"),
    ]
    + state["messages"]
    + [
      HumanMessage(content="""Review the article and provide feedback. if you nedd more information, use this tool
                   if article is good , just say "The article is good and does not nedd any changes" """)
    ]
    
  )

  return {"messages": [response]}

def internet_search_nodes(state:State):  
  """Search the internet based on the messages in the state"""

  message = state['messages']
  last_messages = message[-1]
  tool_call = last_messages.tool_calls[0]
  response = get_information.invoke(input=tool_call.args["query"])
  return {"messages":response}

def decide_internet_search(state:State):
  last_message = state["messages"][-1]
   
  if last_message.tool_calls: #ager tool call ker raha hai internet search hoga
    return "internet_search"
  else:
    return END

agent_builder = StateGraph(State) #"Mere graph ka state structure State class follow karega."

agent_builder.add_node("write_article",write_article_node) #ye hamne nodes form kiye hai
agent_builder.add_node("review_article",review_article_nodes)
agent_builder.add_node("internet_search",internet_search_nodes)

agent_builder.add_edge(START,"write_article")
agent_builder.add_edge("write_article","review_article")
agent_builder.add_conditional_edges("review_article",decide_internet_search,END)
agent_builder.add_edge("internet_search","write_article")
 

agent = agent_builder.compile()


response = agent.invoke({
  "messages":[HumanMessage(content="Write an article about the benefits of maditation")]
})

print(response["messages"][-2].pretty_print())
print(response["messages"][-1].pretty_print())

