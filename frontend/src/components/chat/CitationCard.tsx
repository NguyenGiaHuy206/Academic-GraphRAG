/**
 * Citation Card Component
 */
interface Citation {
  source: string
  title: string
  relevance: number
}

interface CitationCardProps {
  citation: Citation
}

export default function CitationCard({ citation }: CitationCardProps) {
  return (
    <div className="bg-slate-800 p-4 rounded-lg mb-2 border-l-4 border-blue-500">
      <h4 className="font-semibold text-white text-sm">{citation.title}</h4>
      <p className="text-slate-400 text-xs mt-1">{citation.source}</p>
      <div className="mt-2">
        <span className="text-xs bg-blue-500 text-white px-2 py-1 rounded">
          {(citation.relevance * 100).toFixed(0)}% relevant
        </span>
      </div>
    </div>
  )
}
