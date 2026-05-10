/**
 * Graph types
 */
export interface GraphNode {
  id: string
  label: string
  type: string
  properties?: Record<string, unknown>
}

export interface GraphEdge {
  source: string
  target: string
  relation: string
}

export interface Graph {
  nodes: GraphNode[]
  edges: GraphEdge[]
}
