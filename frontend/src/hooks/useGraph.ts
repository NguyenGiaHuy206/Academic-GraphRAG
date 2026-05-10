/**
 * useGraph hook
 */
import { useState, useCallback } from 'react'
import { GraphResponse, queryGraph, getSubgraph } from '@/services/graph'

export const useGraph = () => {
  const [graph, setGraph] = useState<GraphResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchGraph = useCallback(async (query: string) => {
    setLoading(true)
    setError(null)
    try {
      const response = await queryGraph(query)
      setGraph(response)
      return response
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error'
      setError(message)
      throw err
    } finally {
      setLoading(false)
    }
  }, [])

  const fetchSubgraph = useCallback(async (entityId: string) => {
    setLoading(true)
    setError(null)
    try {
      const response = await getSubgraph(entityId)
      setGraph(response)
      return response
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error'
      setError(message)
      throw err
    } finally {
      setLoading(false)
    }
  }, [])

  return {
    graph,
    loading,
    error,
    fetchGraph,
    fetchSubgraph,
  }
}
