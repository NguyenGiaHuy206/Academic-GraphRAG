/**
 * Graph Edge Component
 */
interface GraphEdgeProps {
  from: string
  to: string
  label: string
}

export default function GraphEdge({ from, to, label }: GraphEdgeProps) {
  return null // Edge rendering handled by vis-network
}
