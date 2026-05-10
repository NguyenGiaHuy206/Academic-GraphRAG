/**
 * useChat hook
 */
import { useState, useCallback } from 'react'
import { ChatRequest, ChatResponse, sendMessage } from '@/services/chat'

export const useChat = () => {
  const [messages, setMessages] = useState<ChatResponse[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const chat = useCallback(async (request: ChatRequest) => {
    setLoading(true)
    setError(null)
    try {
      const response = await sendMessage(request)
      setMessages((prev) => [...prev, response])
      return response
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error'
      setError(message)
      throw err
    } finally {
      setLoading(false)
    }
  }, [])

  const clearMessages = useCallback(() => {
    setMessages([])
  }, [])

  return {
    messages,
    loading,
    error,
    chat,
    clearMessages,
  }
}
