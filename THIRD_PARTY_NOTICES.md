# 第三方版权与资料说明

## 校园资料

[backend/data/](backend/data/) 中的学校资料由各自的权利人享有版权。以下两份 PDF 及其内容均不在本项目 [MITNC-1.0](LICENSE) 的授权范围内。

- `2-《2025级本科生手册》.pdf`
- `3-北京化工大学本科生学习指南-2025版.pdf`

代码许可不授予复制、分发这些资料或将其用于模型训练的权利。请按资料本身的授权使用。自行部署时，可将该目录中的文件替换为有权使用的文档。

## 软件依赖与前端素材

- [后端依赖](backend/requirements.txt) 包括 FastAPI、LangChain 系列包、Pydantic、python-dotenv 和 Uvicorn 等。
- [前端应用](frontend/campus-qa-system/package.json) 使用 Vue、Pinia、Vue Router 和 Axios 等。[外层前端清单](frontend/package.json) 另列有 highlight.js 和 markdown-it。
- [网站图标](frontend/campus-qa-system/public/favicon.ico) 和第三方标识不随项目代码一并授权。

来自 create-vue 的原始模板及其生成的样板代码按[上游许可](https://github.com/vuejs/create-vue/blob/main/LICENSE)处理。上游对模板标注 CC0 1.0。wse114 在此基础上创作的代码适用本项目的 [MITNC-1.0](LICENSE)。

各依赖的著作权归其权利人所有。分发包含依赖的构建产物时，请按所用版本的许可要求保留版权声明、许可文本及其他必要说明。
