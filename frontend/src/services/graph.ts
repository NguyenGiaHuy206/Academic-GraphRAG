/**
 * Graph service
 */
import api from './api'

export interface GraphNode {
  id: string
  label: string
  type: string
}

export interface GraphEdge {
  source: string
  target: string
  relation: string
}

export interface GraphResponse {
  nodes: GraphNode[]
  edges: GraphEdge[]
}

export const queryGraph = async (query: string): Promise<GraphResponse> => {
  const response = await api.post('/graph/query', { query })
  return response.data
}

export const getSubgraph = async (entityId: string): Promise<GraphResponse> => {
  const response = await api.get(`/graph/subgraph/${entityId}`)
  return response.data
}
