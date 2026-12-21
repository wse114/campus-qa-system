# 校园QA系统

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

## 项目简介

校园QA系统是一个基于RAG（检索增强生成）技术的智能问答系统，旨在为学生和教职工提供关于校园信息的快速、准确回答。系统通过分析上传的PDF文档（如本科生手册、学习指南等），构建知识库，并利用大语言模型生成相关回答。

### 主要功能
- 基于文档内容的智能问答
- 实时对话交互
- 支持多轮对话
- 前端友好的用户界面

## 技术栈

### 后端
- Python 3.12+
- FastAPI - 高性能Web框架
- LangChain - 大语言模型应用框架
- Chroma DB - 向量数据库
- OpenAI/Ollama - 大语言模型接口

### 前端
- Vue 3 - 前端框架
- Pinia - 状态管理
- Vue Router - 路由管理
- Axios - HTTP客户端
- Vite - 构建工具

## 项目结构

```
campus-qa-system/
├── backend/             # 后端代码
│   ├── API/             # API接口
│   │   ├── core/        # 核心功能模块
│   │   │   ├── document_loader.py  # 文档加载器
│   │   │   ├── memory.py           # 对话记忆管理
│   │   │   └── rag.py              # RAG核心逻辑
│   │   └── chat.py      # 聊天接口
│   ├── chroma_db/       # 向量数据库（忽略上传）
│   ├── data/            # 文档数据
│   ├── .env             # 环境变量（忽略上传）
│   ├── main.py          # 后端入口
│   └── requirements.txt # 依赖包
├── frontend/            # 前端代码
│   └── campus-qa-system/ # Vue项目
│       ├── public/      # 静态资源
│       ├── src/         # 源代码
│       │   ├── api/     # API调用
│       │   ├── components/ # 组件
│       │   ├── router/  # 路由
│       │   ├── stores/  # 状态管理
│       │   ├── App.vue  # 主应用
│       │   └── main.js  # 前端入口
│       ├── package.json # 前端依赖
│       └── vite.config.js # Vite配置
└── .gitignore           # Git忽略文件
```

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd campus-qa-system
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置环境变量

在`backend/.env`文件中配置以下环境变量：

```
# 大语言模型配置
OPENAI_API_KEY=your_openai_api_key  # 或使用OLLAMA

# 向量数据库配置
CHROMA_DB_PATH=./chroma_db

# 服务器配置
HOST=0.0.0.0
PORT=8000
```

### 4. 安装前端依赖

```bash
cd ../frontend/campus-qa-system
npm install
```

## 使用方法

### 1. 启动后端服务

```bash
cd backend
uvicorn main:app --reload
```

后端服务将运行在 `http://localhost:8000`

### 2. 启动前端开发服务器

```bash
cd frontend/campus-qa-system
npm run dev
```

前端服务将运行在 `http://localhost:5173`

### 3. 访问系统

打开浏览器，访问 `http://localhost:5173` 即可使用校园QA系统。

### 4. 添加文档

将PDF文档添加到 `backend/data/` 目录，系统会自动加载并构建知识库。

## 核心功能说明

### 文档加载与处理
- 使用LangChain的文档加载器解析PDF文件
- 将文档分割成小块以提高检索效率
- 生成文档嵌入向量并存储到Chroma DB

### 智能问答流程
1. 用户输入问题
2. 系统检索与问题相关的文档片段
3. 将问题和相关文档发送给大语言模型
4. 模型生成基于文档的回答
5. 系统返回回答给用户

### 对话管理
- 维护对话历史，支持多轮对话
- 基于对话上下文提供更准确的回答

## 注意事项

- 首次运行时，系统会构建向量数据库，可能需要一些时间
- 向量数据库文件较大，已在`.gitignore`中配置忽略上传
- 确保配置了正确的API密钥以使用大语言模型
- 建议使用Python 3.12+和Node.js 20.19.0+以获得最佳性能

## 许可证

本项目中由 wse114 享有著作权的原创代码和文档采用 [MIT + NO CLAUDE（MITNC-1.0）](LICENSE)。本许可不向 Anthropic 及第 2 条列出的其他主体授予使用权。

本许可从加入 MITNC-1.0 的这次提交开始生效。[此前版本](https://github.com/wse114/campus-qa-system/blob/ab2f45593ebe875a5e06cd5d1c46d952976c66db/README.md#许可证)按 MIT 许可已授予的权利保持不变。

学校手册、学习指南等资料不在本许可范围内。详见[第三方版权与资料说明](THIRD_PARTY_NOTICES.md)。
