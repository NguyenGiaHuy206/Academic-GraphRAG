# Graph Schema

## Node Types

### Paper

- id: Unique paper identifier
- title: Paper title
- abstract: Paper abstract
- authors: List of authors
- published_date: Publication date
- venue: Publication venue/conference
- keywords: Associated keywords

### Author

- id: Author identifier
- name: Author name
- affiliation: Author affiliation
- papers: Connected papers

### Concept

- id: Concept identifier
- name: Concept name
- definition: Concept definition
- related_concepts: Related concepts

### Entity

- id: Entity identifier
- name: Entity name
- entity_type: Type of entity
- properties: Custom properties

## Relationship Types

### CITES

- From: Paper
- To: Paper
- Properties: context, confidence

### AUTHORED_BY

- From: Paper
- To: Author
- Properties: author_order

### ASSOCIATED_WITH

- From: Paper
- To: Concept
- Properties: relevance_score

### SIMILAR_TO

- From: Paper
- To: Paper
- Properties: similarity_score

### EXTENDS

- From: Concept
- To: Concept
- Properties: strength

## Graph Queries

- Find papers citing a specific paper
- Find all papers by an author
- Find related papers and concepts
- Find shortest path between concepts
- Get papers in a research area
