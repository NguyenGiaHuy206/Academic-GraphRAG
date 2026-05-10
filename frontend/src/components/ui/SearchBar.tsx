/**
 * Search Bar Component
 */
interface SearchBarProps {
  onSearch: (query: string) => void
  placeholder?: string
}

export default function SearchBar({
  onSearch,
  placeholder = 'Search papers...',
}: SearchBarProps) {
  const handleSubmit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    const formData = new FormData(e.currentTarget)
    const query = formData.get('query') as string
    onSearch(query)
  }

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <input
        name="query"
        type="text"
        placeholder={placeholder}
        className="w-full px-4 py-2 rounded-lg bg-slate-800 text-white placeholder-slate-400"
      />
    </form>
  )
}
