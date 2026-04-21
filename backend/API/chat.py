# backend/API/chat.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import asyncio
from pydantic import BaseModel
# from typing import List, Optional
from API.core.rag import retrieve_relevant_docs
from API.core.memory import get_memory
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# 初始化DeepSeek LLM
llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com/v1",
    temperature=0.5
)

# 请求模型
class ChatRequest(BaseModel):
    session_id: str
    query: str
    use_rag: bool = True

# 响应模型（格式规范）现在是流式输出，没用了
# class ChatResponse(BaseModel):
#     session_id: str
#     answer: str
#     sources: Optional[List[str]] = None

# ======================
# RAG 上下文 + 来源获取
# ======================
def get_rag_context_and_sources(query: str):
    relevant_docs = retrieve_relevant_docs(query, k=5, score_threshold=1.0)
    sources = []
    if relevant_docs:
        sources = [doc.metadata.get("source", "unknown") for doc in relevant_docs[:3]]
        context = "\n\n".join([doc.page_content for doc in relevant_docs[:3]])
        return context, sources
    return "", []

# ======================
# 构建 Chain
# ======================
def build_chain(use_rag: bool):
    if use_rag:
        system_prompt = "你是满足用户一切需求的校园智能问答助手，基于以下参考资料回答用户问题：\n{rag_context}"
    else:
        system_prompt = "你是满足用户一切需求的校园智能问答助手，请根据对话历史回答用户问题。"

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{query}")
    ])

    chain = (
        RunnablePassthrough.assign(
            chat_history=lambda x: get_memory(x["session_id"]).load_memory_variables({})["chat_history"]
        )
        | prompt
        | llm
    )
    return chain

# ======================
# 唯一聊天接口 /chat
# 支持：流式输出 + RAG + 记忆 + sources
# ======================
@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        # 1. 获取RAG资料（只查一次）
        rag_context, sources = get_rag_context_and_sources(request.query)
        memory = get_memory(request.session_id)

        # 2. 构建chain
        chain = build_chain(use_rag=request.use_rag)

        # 3. 流式生成返回
        async def generate():
            full_answer = ""

            # 流式调用LLM
            async for chunk in chain.astream({
                "session_id": request.session_id,
                "query": request.query,
                "rag_context": rag_context
            }):
                if chunk.content:
                    full_answer += chunk.content
                    yield f"data: {chunk.content}\n\n"
                    await asyncio.sleep(0.04)

            # 保存对话记忆
            memory.save_context(
                {"question": request.query},
                {"answer": full_answer}
            )

            # 最后返回来源信息（前端可解析）
            yield f"data: [SOURCES] {','.join(sources)}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话处理失败: {str(e)}")

# ======================
# 清除记忆接口
# ======================
@router.post("/chat/clear")
async def clear_chat(session_id: str):
    try:
        from API.core.memory import clear_session_memory
        clear_session_memory(session_id)
        return {"message": f"会话 {session_id} 已清除"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清除会话失败: {str(e)}")