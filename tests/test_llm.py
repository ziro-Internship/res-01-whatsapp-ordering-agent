from langchain_core.messages import HumanMessage

from app.llm import OfflineLLM


def get_tool_call(text):
    llm = OfflineLLM()
    response = llm.invoke([HumanMessage(content=text)])
    return response.tool_calls[0]


def test_search_menu_extracts_food_name():
    call = get_tool_call("search menu Chicken Biryani")

    assert call["name"] == "search_menu"
    assert call["args"]["query"] == "Chicken Biryani"


def test_availability_extracts_exact_food_name():
    call = get_tool_call("is Chicken Biryani available?")

    assert call["name"] == "check_item_availability"
    assert call["args"]["item_name"] == "Chicken Biryani"
