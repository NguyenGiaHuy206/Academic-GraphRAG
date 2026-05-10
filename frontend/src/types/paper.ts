/**
 * Paper types
 */
export interface Paper {
  id: string
  title: string
  authors: string[]
  abstract: string
  publishedAt: Date
  source: string
  url?: string
  citations: string[]
  topics: string[]
}

export interface PaperMetadata {
  totalPapers: number
  topics: string[]
  dateRange: {
    start: Date
    end: Date
  }
}
