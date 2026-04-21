# from langchain_classic.memory import ConversationSummaryBufferMemory
# from langchain_openai import ChatOpenAI
# import os
# from dotenv import load_dotenv
from langchain_classic.memory import ConversationBufferWindowMemory

# load_dotenv()

# 会话记忆管理
session_memories = {}

def get_memory(session_id: str = "default"):
    """获取指定会话的记忆
    - session_id: 会话ID
    - 返回: 该会话的记忆实例
    """
    if session_id not in session_memories:
        # 保留最近 5 轮对话
        memory = ConversationBufferWindowMemory(
            k=5,                  # 最近5轮
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        session_memories[session_id] = memory
    return session_memories[session_id]

def clear_session_memory(session_id: str):
    """清除指定会话的记忆
    - session_id: 会话ID
    """
    if session_id in session_memories:
        del session_memories[session_id]

def clear_all_memories():
    """清除所有会话记忆"""
    session_memories.clear()