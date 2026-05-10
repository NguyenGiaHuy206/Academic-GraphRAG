/**
 * Chat Box Component
 */
export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  citations?: Citation[]
}

export interface Citation {
  source: string
  title: string
  relevance: number
}

export default function ChatBox() {
  return (
    <div className="flex flex-col h-screen bg-slate-900">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4">
        {/* Messages will be rendered here */}
      </div>

      {/* Input Area */}
      <div className="p-4 border-t border-slate-700">
        <form className="flex gap-2">
          <input
            type="text"
            placeholder="Ask a question about research papers..."
            className="flex-1 px-4 py-2 rounded-lg bg-slate-800 text-white"
          />
          <button
            type="submit"
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Send
          </button>
        </form>
      </div>
    </div>
  )
}
