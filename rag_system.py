"""
RAG (Retrieval Augmented Generation) System
Provides character knowledge base with semantic search
"""

import chromadb
from chromadb.config import Settings
import os
from sentence_transformers import SentenceTransformer

class CharacterKnowledgeBase:
    """Manages character knowledge retrieval using ChromaDB"""
    
    def __init__(self):
        # Initialize ChromaDB client (in-memory for simplicity)
        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True
        ))
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Create or get collection
        try:
            self.collection = self.client.get_collection("character_knowledge")
        except:
            self.collection = self.client.create_collection("character_knowledge")
        
        # Load knowledge base if empty
        if self.collection.count() == 0:
            self.load_knowledge_base()
    
    def load_knowledge_base(self):
        """Load character knowledge from text files"""
        knowledge_dir = "character_knowledge"
        
        if not os.path.exists(knowledge_dir):
            print(f"Warning: {knowledge_dir} directory not found")
            return
        
        for filename in os.listdir(knowledge_dir):
            if filename.endswith('.txt'):
                character_name = filename.replace('.txt', '').replace('_', ' ').title()
                filepath = os.path.join(knowledge_dir, filename)
                
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Split into chunks (paragraphs)
                chunks = [chunk.strip() for chunk in content.split('\n\n') if chunk.strip()]
                
                # Add to ChromaDB
                for i, chunk in enumerate(chunks):
                    self.collection.add(
                        documents=[chunk],
                        metadatas=[{"character": character_name, "chunk_id": i}],
                        ids=[f"{character_name}_{i}"]
                    )
                
                print(f"Loaded {len(chunks)} knowledge chunks for {character_name}")
    
    def retrieve_context(self, character_name, query, top_k=3):
        """
        Retrieve relevant context for a character based on query
        
        Args:
            character_name: Name of the character
            query: User's question
            top_k: Number of relevant chunks to retrieve
        
        Returns:
            String containing relevant context
        """
        try:
            # Search for relevant chunks
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where={"character": character_name}
            )
            
            if results['documents'] and len(results['documents'][0]) > 0:
                # Combine retrieved chunks
                context = "\n\n".join(results['documents'][0])
                return context
            else:
                return ""
        
        except Exception as e:
            print(f"Error retrieving context: {e}")
            return ""
    
    def get_statistics(self):
        """Get knowledge base statistics"""
        total_chunks = self.collection.count()
        
        # Get unique characters
        all_items = self.collection.get()
        characters = set(meta['character'] for meta in all_items['metadatas'])
        
        return {
            "total_chunks": total_chunks,
            "characters_with_knowledge": list(characters),
            "num_characters": len(characters)
        }