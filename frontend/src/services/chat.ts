/**
 * Chat service
 */
import api from './api'

export interface ChatRequest {
  query: string
  contextLimit?: number
  includeCitations?: boolean
}

export interface Citation {
  source: string
  title: string
  relevance: number
}

export interface ChatResponse {
  answer: string
  citations: Citation[]
  confidence: number
}

export const sendMessage = async (request: ChatRequest): Promise<ChatResponse> => {
  const response = await api.post('/chat', request)
  return response.data
}

export const streamChat = async (request: ChatRequest) => {
  const response = await api.post('/chat/stream', request)
  return response.data
}
