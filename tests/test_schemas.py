from langchain_core.messages import HumanMessage

from app.llm import OfflineLLM
from app.schemas import AssistantResponse


def test_structured_output_for_lookup():
    llm = OfflineLLM().with_structured_output(AssistantResponse)

    result = llm.invoke(
        [HumanMessage(content="find Hyderabad")]
    )

    assert isinstance(result, AssistantResponse)
    assert result.intent == "lookup_record"
    assert result.tool_name == "lookup_record"
    assert result.requires_approval is False


def test_structured_output_for_message():
    llm = OfflineLLM().with_structured_output(AssistantResponse)

    result = llm.invoke(
        [HumanMessage(content="send Ravi: order ready")]
    )

    assert isinstance(result, AssistantResponse)
    assert result.intent == "send_message"
    assert result.requires_approval is True
