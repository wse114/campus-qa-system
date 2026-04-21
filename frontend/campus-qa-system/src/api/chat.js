import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const chatAPI = {
  /**
   * 发送对话请求
   * @param {string} sessionId - 会话ID
   * @param {string} query - 用户问题
   * @param {boolean} useRag - 是否启用RAG
   */
  sendMessage(sessionId, query, useRag = true) {
    return axios.post(`${API_BASE_URL}/api/chat`, {
      session_id: sessionId,
      query: query,
      use_rag: useRag
    })
  },

  /**
   * 清除会话历史
   * @param {string} sessionId - 会话ID
   */
  clearSession(sessionId) {
    return axios.post(`${API_BASE_URL}/api/chat/clear?session_id=${sessionId}`)
  }
}

export default chatAPI
