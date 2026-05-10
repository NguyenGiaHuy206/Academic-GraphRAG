/**
 * Graph Node Component
 */
interface GraphNodeProps {
  id: string
  label: string
  type: string
}

export default function GraphNode({ id, label, type }: GraphNodeProps) {
  return (
    <div className="px-3 py-1 rounded-full bg-blue-600 text-white text-sm font-semibold">
      {label}
    </div>
  )
}
