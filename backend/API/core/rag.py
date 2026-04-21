# backend/API/core/rag.py
from langchain_chroma import Chroma
#from langchain_ollama import OllamaEmbeddings
from typing import List, Optional
from .document_loader import get_embeddings

# 全局向量库实例
vectordb: Optional[Chroma] = None

def init_vectordb():
    """初始化向量库"""
    global vectordb
    if vectordb is None:
        # 嵌入模型（使用共享配置）
        embeddings = get_embeddings()
        
        # 加载已有的向量库
        vectordb = Chroma(
            embedding_function=embeddings,
            persist_directory="./chroma_db"
        )
        print("向量库加载完成")
    return vectordb

def retrieve_relevant_docs(
    query: str,
    k: int = 3,  # 检索前k个最相关的
    score_threshold: float = 1.0  # 相关性阈值
) -> List:
    """
    检索与查询相关的文档
    - query: 用户问题
    - k: 返回前k个结果
    - score_threshold: 相关性得分阈值
    """
    try:
        # 确保向量库已初始化
        db = init_vectordb()
        
        # 相似性搜索
        results = db.similarity_search_with_score(
            query=query,
            k=k
        )
        
        # 过滤并返回结果
        relevant_docs = []
        for doc, score in results:
            if score < score_threshold:  # 得分越低，相似度越高
                relevant_docs.append(doc)
        
        return relevant_docs
    except Exception as e:
        print(f"检索失败: {str(e)}")
        return []

# 初始化向量库
init_vectordb()