from typing import Dict, Any, List, Optional
import asyncio
import random

class VectorSearchTool:
    """Stub vector search tool for RAG pipeline"""
    
    def __init__(self):
        self.name = "VectorSearchTool"
        self.description = "Provides semantic search capabilities for ERP documents and data"
        
        # Mock knowledge base
        self.mock_documents = [
            {
                "id": "doc_001",
                "content": "Revenue recognition policies for subscription services",
                "category": "finance",
                "relevance_score": 0.95
            },
            {
                "id": "doc_002", 
                "content": "Inventory management best practices and reorder procedures",
                "category": "inventory",
                "relevance_score": 0.92
            },
            {
                "id": "doc_003",
                "content": "Customer onboarding process and retention strategies",
                "category": "customers",
                "relevance_score": 0.88
            },
            {
                "id": "doc_004",
                "content": "Invoice processing workflow and payment terms",
                "category": "invoices", 
                "relevance_score": 0.90
            },
            {
                "id": "doc_005",
                "content": "Sales pipeline management and forecasting methods",
                "category": "sales",
                "relevance_score": 0.87
            }
        ]
    
    async def search(self, query: str, top_k: int = 3, threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Perform semantic search (mock implementation)"""
        await asyncio.sleep(0.3)  # Simulate vector search time
        
        query_lower = query.lower()
        
        # Simple keyword matching for mock results
        relevant_docs = []
        
        for doc in self.mock_documents:
            score = 0.0
            
            # Check for keyword matches
            if any(word in doc["content"].lower() for word in query_lower.split()):
                score = doc["relevance_score"] + random.uniform(-0.1, 0.1)
            elif any(word in doc["category"] for word in query_lower.split()):
                score = doc["relevance_score"] * 0.8 + random.uniform(-0.05, 0.05)
            
            if score >= threshold:
                relevant_docs.append({
                    **doc,
                    "search_score": round(score, 3)
                })
        
        # Sort by relevance and return top_k
        relevant_docs.sort(key=lambda x: x["search_score"], reverse=True)
        
        return {
            "query": query,
            "results": relevant_docs[:top_k],
            "total_found": len(relevant_docs),
            "search_time_ms": 300,
            "method": "mock_vector_search"
        }
    
    async def add_document(self, content: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Add document to vector store (mock implementation)"""
        await asyncio.sleep(0.1)
        
        doc_id = f"doc_{random.randint(1000, 9999)}"
        
        return {
            "document_id": doc_id,
            "status": "added",
            "content_length": len(content),
            "metadata": metadata,
            "embedding_dimensions": 768,  # Mock embedding size
            "indexed": True
        }
    
    async def get_similar_documents(self, doc_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Find similar documents (mock implementation)"""
        await asyncio.sleep(0.2)
        
        # Return random similar documents
        similar = random.sample(self.mock_documents, min(top_k, len(self.mock_documents)))
        
        return {
            "source_document": doc_id,
            "similar_documents": [
                {**doc, "similarity_score": random.uniform(0.7, 0.95)}
                for doc in similar
            ],
            "method": "cosine_similarity"
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        return {
            "total_documents": len(self.mock_documents),
            "embedding_model": "mock-embeddings-v1",
            "vector_dimensions": 768,
            "index_type": "mock_faiss",
            "last_updated": "2024-10-02T16:35:00Z"
        }
