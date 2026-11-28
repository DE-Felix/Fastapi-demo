/**
 * API配置文件
 * 包含API基础URL和AI问答接口地址
 */

// API基础URL配置
export const apiConfig = {
  // 后端API基础URL
  baseURL: 'http://127.0.0.1:8000',
}

// AI 问答接口：由后端代理转发到 DashScope，密钥只保存在后端 .env
export const aiChatConfig = {
  apiEndpoint: `${apiConfig.baseURL}/api/ai/chat`,
}
