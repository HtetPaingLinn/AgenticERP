#!/usr/bin/env python3
"""
Test script for RAG pipeline functionality
"""
import asyncio
import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

async def test_agents():
    """Test agent functionality"""
    print("🤖 Testing Agents...")
    
    try:
        from agents import LeadAgent
        
        agent = LeadAgent()
        print(f"✅ LeadAgent created: {agent.name}")
        print(f"📋 Capabilities: {', '.join(agent.get_capabilities())}")
        
        # Test queries
        test_queries = [
            "What's our revenue this quarter?",
            "Show me inventory levels",
            "How many outstanding invoices do we have?",
            "Tell me about our customers"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            response = await agent.process_query(query)
            print(f"💬 Response: {response['response']}")
            print(f"📊 Category: {response['category']}, Confidence: {response['confidence']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Agent test failed: {e}")
        return False

async def test_tools():
    """Test database and vector search tools"""
    print("\n🔧 Testing Tools...")
    
    try:
        from tools import DatabaseTool, VectorSearchTool
        
        # Test DatabaseTool
        db_tool = DatabaseTool()
        print(f"✅ DatabaseTool created: {db_tool.name}")
        
        revenue_data = await db_tool.query_revenue()
        print(f"💰 Revenue query: ${revenue_data['data']['total']:,}")
        
        inventory_data = await db_tool.query_inventory()
        print(f"📦 Inventory items: {inventory_data['data']['total_items']}")
        
        # Test VectorSearchTool
        vector_tool = VectorSearchTool()
        print(f"✅ VectorSearchTool created: {vector_tool.name}")
        
        search_results = await vector_tool.search("revenue recognition")
        print(f"🔍 Vector search found: {search_results['total_found']} documents")
        
        stats = vector_tool.get_stats()
        print(f"📊 Vector store: {stats['total_documents']} documents")
        
        return True
        
    except Exception as e:
        print(f"❌ Tools test failed: {e}")
        return False

async def test_integration():
    """Test full integration"""
    print("\n🔗 Testing Integration...")
    
    try:
        from agents import LeadAgent
        from tools import DatabaseTool, VectorSearchTool
        
        agent = LeadAgent()
        db_tool = DatabaseTool()
        vector_tool = VectorSearchTool()
        
        # Simulate full RAG pipeline
        query = "What's our quarterly revenue and how does it compare?"
        
        print(f"🔍 Processing: {query}")
        
        # Step 1: Agent processes query
        agent_response = await agent.process_query(query)
        
        # Step 2: Database lookup (simulated)
        if "revenue" in agent_response["category"]:
            db_data = await db_tool.query_revenue()
            print(f"📊 Database lookup: ${db_data['data']['total']:,}")
        
        # Step 3: Vector search for context
        vector_results = await vector_tool.search(query)
        print(f"🔍 Vector search: {vector_results['total_found']} relevant docs")
        
        # Step 4: Final response
        print(f"💬 Final response: {agent_response['response']}")
        print(f"🎯 Confidence: {agent_response['confidence']:.2f}")
        print(f"🛠️  Tools used: {', '.join(agent_response['tools_used'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

async def main():
    """Main test function"""
    print("🧪 Testing Agentic ERP RAG Pipeline")
    print("=" * 50)
    
    tests = [
        ("Agents", test_agents),
        ("Tools", test_tools), 
        ("Integration", test_integration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📋 Test Results:")
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} {test_name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All RAG pipeline tests passed!")
        print("\n📋 Next steps:")
        print("1. Start RAG server: python rag_server.py")
        print("2. Test endpoints: http://localhost:8000/ai/chat")
        print("3. Ready for Step 6: Next.js integration")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    asyncio.run(main())
