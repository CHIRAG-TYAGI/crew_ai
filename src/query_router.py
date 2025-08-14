from crewai import Agent, Task, Crew
from typing import List, Dict
import os
from dotenv import load_dotenv

class QueryRouter:
    def __init__(self):
        load_dotenv()
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        if not self.groq_api_key:
            raise ValueError("Groq API key not found in environment variables")

    def create_agents(self):
        """Create the specialized agents for different tasks"""
        
        router_agent = Agent(
            role='Query Router',
            goal='Route queries to the most appropriate information source',
            backstory='Expert at analyzing queries and determining the best source for information',
            llm_model='llama3-8b',
            api_key=self.groq_api_key
        )

        research_agent = Agent(
            role='Research Specialist',
            goal='Find and analyze information from multiple sources',
            backstory='Expert at combining and analyzing information from different sources',
            llm_model='llama3-8b',
            api_key=self.groq_api_key
        )

        return router_agent, research_agent

    def route_query(self, query: str, local_docs_available: bool = True) -> Dict:
        """
        Route the query to appropriate information sources
        """
        router_agent, research_agent = self.create_agents()

        routing_task = Task(
            description=f"""
            Analyze this query and determine the best source(s) for information:
            Query: {query}
            Local documents available: {local_docs_available}
            
            Return a JSON with these fields:
            - use_local_docs (boolean)
            - use_web_search (boolean)
            - reasoning (string)
            """,
            agent=router_agent
        )

        crew = Crew(
            agents=[router_agent, research_agent],
            tasks=[routing_task]
        )

        result = crew.kickoff()
        return result
