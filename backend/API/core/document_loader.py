# backend/core/document_loader.py
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

def get_embeddings():
    """获取嵌入模型实例（共享配置）"""
    return OllamaEmbeddings(
        model="qwen3-embedding:0.6b-fp16",
        base_url="http://localhost:11434"
    )

# ====================== 【函数1】加载并切分所有PDF ======================
def load_and_split_all_pdfs(data_dir: str = "data/"):
    """
    加载文件夹中的所有PDF并切分成文本块
    """
    # 加载整个文件夹里的所有PDF
    loader = PyPDFDirectoryLoader(data_dir)
    all_docs = loader.load()
    print(f"PDF 加载完成，总页数：{len(all_docs)}")

    # 切分文档
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    split_docs = text_splitter.split_documents(all_docs)
    print(f"文档分割完成，总块数：{len(split_docs)}")
    
    return split_docs

# ====================== 【函数2】创建向量库 ======================
def build_chroma_vector_store(
    split_docs,
    model_name: str = "qwen3-embedding:0.6b-fp16",
    persist_dir: str = "./chroma_db"
):
    """
    接收切分好的文本块，构建向量库
    """
    # 嵌入模型（使用共享配置）
    embeddings = get_embeddings()

    # 存入 Chroma
    vectordb = Chroma.from_documents(
        documents=split_docs,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    
    print("向量库构建完成！已保存到 ./chroma_db")
    return vectordb

# ====================== 【主入口】直接运行 ======================
if __name__ == "__main__":
    # 1. 加载并切分
    docs = load_and_split_all_pdfs()
    
    # 2. 构建向量库
    build_chroma_vector_store(docs)