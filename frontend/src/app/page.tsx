/**
 * Home page component
 */
export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-slate-900 to-slate-800">
      <div className="container mx-auto px-4 py-20">
        <h1 className="text-4xl font-bold text-white mb-4">GraphScholar</h1>
        <p className="text-xl text-slate-300 mb-8">
          AI-powered research paper discovery using Graph-based Retrieval Augmented Generation
        </p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div className="bg-slate-700 p-6 rounded-lg">
            <h2 className="text-2xl font-semibold text-white mb-2">Chat</h2>
            <p className="text-slate-300">Ask questions about research papers</p>
          </div>
          <div className="bg-slate-700 p-6 rounded-lg">
            <h2 className="text-2xl font-semibold text-white mb-2">Graph</h2>
            <p className="text-slate-300">Explore knowledge graph</p>
          </div>
          <div className="bg-slate-700 p-6 rounded-lg">
            <h2 className="text-2xl font-semibold text-white mb-2">Explorer</h2>
            <p className="text-slate-300">Browse and discover papers</p>
          </div>
        </div>
      </div>
    </main>
  )
}
