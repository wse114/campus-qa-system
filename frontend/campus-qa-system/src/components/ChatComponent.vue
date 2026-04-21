<template>
  <div class="chat-container">
    <!-- 消息列表 -->
    <div class="message-list" ref="messageList">
      <div v-for="(msg, index) in messages" :key="index"
            :class="['message', msg.role === 'user' ? 'user-message' : 'ai-message']">
        <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
        <div v-if="msg.sources && msg.sources.length > 0" class="sources">
          <span class="sources-label">参考资料：</span>
          <span v-for="(source, i) in msg.sources" :key="i" class="source-item">
            {{ source }}
          </span>
        </div>
      </div>
      <div v-if="loading" class="loading">AI正在思考中...</div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <input
        v-model="inputText"
        @keyup.enter="sendMessage"
        placeholder="请输入您的问题..."
        :disabled="loading"
      />
      <button @click="sendMessage" :disabled="loading || !inputText.trim()">
        发送
      </button>
      <button @click="clearHistory" class="clear-btn">
        清除会话
      </button>
    </div>
  </div>
</template>

<script>
import chatAPI from '@/api/chat'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'

export default {
  name: 'ChatComponent',
  data() {
    return {
      sessionId: '',      // 会话ID
      inputText: '',      // 输入框文本
      messages: [],       // 消息列表
      loading: false,     // 加载状态
      md: new MarkdownIt({
        highlight: function (str, lang) {
          if (lang && hljs.getLanguage(lang)) {
            try {
              return hljs.highlight(str, { language: lang }).value
            } catch {
              // 高亮失败时忽略，不做处理
            }
          }
          return str;
          // return '' // 不高亮
        }
      })
    }
  },
  created() {
    // 页面加载时生成唯一会话ID
    this.sessionId = 'user_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
  },
  methods: {
    renderMarkdown(content) {
      return this.md.render(content)
    },

    async sendMessage() {
      if (!this.inputText.trim() || this.loading) return

      const userMessage = this.inputText.trim()
      this.inputText = '' // 清空输入框
      this.loading = true

      // 添加用户消息到列表
      this.messages.push({
        role: 'user',
        content: userMessage,
        sources: []
      })

      // 滚动到底部
      this.$nextTick(() => {
        this.$refs.messageList.scrollTop = this.$refs.messageList.scrollHeight
      })

      // 添加AI消息占位符
      const aiMessageIndex = this.messages.length
      this.messages.push({
        role: 'ai',
        content: '',
        sources: []
      })

      try {
        // 使用fetch进行流式请求
        const response = await fetch('http://localhost:8000/api/chat', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            session_id: this.sessionId,
            query: userMessage,
            use_rag: true
          })
        })

        // 检查响应是否为JSON
        const contentType = response.headers.get('content-type')
        if (contentType && contentType.includes('application/json')) {
          // 如果是JSON响应，解析后处理
          const data = await response.json()
          this.messages[aiMessageIndex].content = data.answer
          this.messages[aiMessageIndex].sources = data.sources || []

          // 滚动到底部
          this.$nextTick(() => {
            this.$refs.messageList.scrollTop = this.$refs.messageList.scrollHeight
          })
        } else {
          // 处理SSE格式的流式响应
          const reader = response.body.getReader()
          const decoder = new TextDecoder()
          let buffer = ''

          while (true) {
            const { done, value } = await reader.read()
            if (done) break

            const chunk = decoder.decode(value, { stream: true })
            buffer += chunk

            // 按行分割处理
            const lines = buffer.split('\n\n')
            buffer = lines.pop() || ''

            for (const line of lines) {
              if (!line.trim()) continue

              // 解析SSE格式: data: xxx
              if (line.startsWith('data: ')) {
                const data = line.substring(6).trim()

                // 处理特殊标记
                if (data === '[DONE]') {
                  // 流式输出结束
                  break
                } else if (data.startsWith('[SOURCES]')) {
                  // 处理来源信息
                  const sourcesData = data.substring(9).trim()
                  if (sourcesData) {
                    this.messages[aiMessageIndex].sources = sourcesData.split(',').map(s => s.trim())
                  }
                } else if (data) {
                  // 累加内容
                  this.messages[aiMessageIndex].content += data

                  // 滚动到底部
                  this.$nextTick(() => {
                    this.$refs.messageList.scrollTop = this.$refs.messageList.scrollHeight
                  })
                }
              }
            }
          }
        }
      } catch (error) {
        console.error('发送消息失败:', error)
        this.messages[aiMessageIndex].content = '抱歉，发生了错误，请稍后重试。'
        this.messages[aiMessageIndex].sources = []
      } finally {
        this.loading = false
      }
    },

    async clearHistory() {
      if (!this.sessionId) return

      try {
        await chatAPI.clearSession(this.sessionId)
        this.messages = []
      } catch (error) {
        console.error('清除会话失败:', error)
      }
    }
  }
}
</script>

<style scoped>
.chat-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.message-list {
  height: 500px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 20px;
}

.message {
  margin-bottom: 15px;
  padding: 10px 15px;
  border-radius: 8px;
}

.user-message {
  background-color: #e3f2fd;
  margin-left: 50px;
}

.ai-message {
  background-color: #f5f5f5;
  margin-right: 50px;
}

.message-content {
  line-height: 1.6;
  white-space: pre-wrap;
}

/* Markdown样式 */
.message-content :deep(h1),
.message-content :deep(h2),
.message-content :deep(h3) {
  margin: 10px 0;
  font-weight: bold;
}

.message-content :deep(h1) {
  font-size: 1.5em;
}

.message-content :deep(h2) {
  font-size: 1.3em;
}

.message-content :deep(h3) {
  font-size: 1.1em;
}

.message-content :deep(p) {
  margin: 8px 0;
  line-height: 1.6;
}

.message-content :deep(ul),
.message-content :deep(ol) {
  margin: 8px 0 8px 20px;
}

.message-content :deep(li) {
  margin: 4px 0;
}

.message-content :deep(code) {
  background-color: #f4f4f4;
  padding: 2px 4px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 0.9em;
}

.message-content :deep(pre) {
  background-color: #f4f4f4;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
  margin: 10px 0;
}

.message-content :deep(pre code) {
  background-color: transparent;
  padding: 0;
  border-radius: 0;
}

.message-content :deep(blockquote) {
  border-left: 4px solid #ddd;
  padding-left: 10px;
  margin: 10px 0;
  color: #666;
}

.message-content :deep(strong) {
  font-weight: bold;
}

.message-content :deep(em) {
  font-style: italic;
}

.sources {
  margin-top: 8px;
  font-size: 12px;
  color: #666;
}

.sources-label {
  font-weight: bold;
}

.source-item {
  background-color: #eee;
  padding: 2px 6px;
  border-radius: 4px;
  margin-right: 5px;
}

.loading {
  text-align: center;
  color: #999;
  padding: 10px;
}

.input-area {
  display: flex;
  gap: 10px;
}

.input-area input {
  flex: 1;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
}

.input-area button {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.input-area button:first-of-type {
  background-color: #4285f4;
  color: white;
}

.input-area button:first-of-type:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.clear-btn {
  background-color: #f44336;
  color: white;
}

.clear-btn:hover {
  background-color: #d32f2f;
}
</style>
