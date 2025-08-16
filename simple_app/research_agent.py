from typing import List, Dict
from crewai import Agent, Task, Crew
import os
from dotenv import load_dotenv
from datetime import datetime
import pytz

# Configure CrewAI to use Groq by default
os.environ["CREWAI_LLM_PROVIDER"] = "groq"
os.environ["CREWAI_LLM_MODEL"] = "llama3-8b"

class ResearchAgent:
    def __init__(self):
        load_dotenv()
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        if not self.groq_api_key:
            raise ValueError("Groq API key not found in environment variables")

    def analyze_and_combine(self, query: str, local_results: List[str], web_results: List[Dict]) -> Dict:
        """
        Use CrewAI to analyze and combine results from both local and web sources
        """
        print("\n[INFO] Starting research agent analysis...")
        print(f"[INFO] Query: {query}")
        print(f"[INFO] Number of local results: {len(local_results)}")
        print(f"[INFO] Number of web results: {len(web_results)}")
        
        # Get current date and time
        current_time = datetime.now(pytz.UTC)
        formatted_time = current_time.strftime("%Y-%m-%d %H:%M:%S UTC")
        print(f"[INFO] Current time: {formatted_time}")
        
        # Create specialized agents
        researcher = Agent(
            role='Research Analyst',
            goal='Analyze and combine information from multiple sources to provide accurate answers',
            backstory='Expert at analyzing technical papers and web content. Always includes current date/time when relevant.',
            llm_model='llama3-8b',
            api_key=self.groq_api_key,
            provider='groq',
            llm_config={
                'model': 'llama3-8b',
                'provider': 'groq',
                'config': {
                    'api_key': self.groq_api_key,
                    'model': 'llama3-8b',
                }
            }
        )

        fact_checker = Agent(
            role='Fact Checker',
            goal='Verify information accuracy and cite sources properly',
            backstory='Expert at validating technical information and citing sources',
            llm_model='llama3-8b',
            api_key=self.groq_api_key,
            provider='groq',
            llm_config={
                'model': 'llama3-8b',
                'provider': 'groq',
                'config': {
                    'api_key': self.groq_api_key,
                    'model': 'llama3-8b',
                }
            }
        )

        summarizer = Agent(
            role='Content Summarizer',
            goal='Create concise and clear summaries while maintaining key information',
            backstory='Expert at distilling complex information into clear, concise summaries without losing important details',
            llm_model='llama3-8b',
            api_key=self.groq_api_key,
            provider='groq',
            llm_config={
                'model': 'llama3-8b',
                'provider': 'groq',
                'config': {
                    'api_key': self.groq_api_key,
                    'model': 'llama3-8b',
                }
            }
        )

        # Create tasks
        analysis_task = Task(
            description=f"""
            Analyze the following information and create a comprehensive answer.
            Current date and time: {formatted_time}
            
            Query: {query}
            
            Local Document Information:
            {local_results}
            
            Web Search Results:
            {[result.get('content', result.get('text', '')) for result in web_results]}
            
            Important Instructions:
            1. If the question asks about current date/time or recent events, always include that information
            2. Always use web search results when available, especially for current information
            3. For technical questions, combine information from both the paper and web sources
            4. Provide a detailed answer with proper citations
            """,
            agent=researcher,
            expected_output="""A comprehensive answer that:
            1. Addresses the query directly
            2. Incorporates relevant information from both local and web sources
            3. Includes current date/time when relevant
            4. Provides proper citations
            5. Returns the answer as a string
            """
        )

        verification_task = Task(
            description="""
            Review the response and provide a natural, conversational answer while ensuring accuracy.
            Highlight any discrepancies or conflicts between sources.
            """,
            agent=fact_checker,
            expected_output="""A natural, conversational response that:
            1. Provides accurate information in a friendly tone
            2. Mentions sources when relevant but without formal citations
            3. Keeps the answer clear and straightforward
            4. Returns the response as a string
            """
        )

        summarization_task = Task(
            description="""
            Create a concise summary of the verified information, highlighting the key points
            and maintaining essential details in a clear format.
            """,
            agent=summarizer,
            expected_output="""A concise summary that:
            1. Captures the main points of the verified information
            2. Is easy to understand
            3. Maintains accuracy while being brief
            4. Returns the summary as a string
            """
        )

        print("[INFO] Creating and running research crew...")
        
        try:
            # Create and run the crew
            print("[INFO] Creating crew with research and fact-checking agents...")
            crew = Crew(
                agents=[researcher, fact_checker, summarizer],
                tasks=[analysis_task, verification_task, summarization_task],
                llm_model='llama3-8b',
                api_key=self.groq_api_key,
                provider='groq'
            )

            print("[INFO] Starting crew analysis...")
            result = crew.kickoff()
            print("[INFO] Crew analysis complete")
            print(f"[INFO] Result type: {type(result)}")
            
            # Process the results
            if isinstance(result, list):
                final_answer = result[-1] if result else "No answer available"
            else:
                final_answer = str(result)
            
            # Create a summary from the answer
            summary_lines = [s.strip() for s in str(final_answer).split('.') if s.strip()]
            summary_result = "Key Points:\n• " + "\n• ".join(summary_lines[:3])
            
            result = final_answer
            
        except Exception as e:
            print(f"[ERROR] Error during crew analysis: {str(e)}")
            raise

        # Process and format the result with separate summary
        formatted_result = {
            "answer": result,
            "summary": summary_result,
            "sources": [
                *[f"Local: {source}" for source in set(local_results)],
                *[f"Web: {result.get('url', result.get('link', 'Unknown Source'))}" for result in web_results]
            ]
        }
        
        print("[INFO] Research agent analysis complete")
        return formatted_result
