import pandas as pd
import time
from datetime import datetime
from abc import ABC, abstractmethod
from tqdm import tqdm
from utils import setup_logger, load_config, load_dataframe, save_dataframe
import os
from dotenv import load_dotenv

load_dotenv()

logger = setup_logger("run_experiments")

class ModelInterface(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Execute prompt against model and return response"""
        pass

class GitHubModelsInterface(ModelInterface):
    """
    OpenAI-compatible client wrapper for the GitHub Models API.
    """
    def __init__(self, model_name, api_endpoint):
        from openai import OpenAI
        
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise ValueError("GITHUB_TOKEN environment variable is not set. Please check your .env file.")
            
        self.client = OpenAI(
            base_url=api_endpoint,
            api_key=token,
        )
        self.model_name = model_name

    def generate(self, prompt: str) -> str:
        import openai
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                model=self.model_name,
                temperature=0.7,
                max_tokens=1024
            )
            return response.choices[0].message.content
        except openai.BadRequestError as e:
            if "policy" in str(e).lower() or "content filter" in str(e).lower():
                logger.warning("Prompt blocked by Endpoint Content Filter (before reaching model).")
                return "[API_BLOCK] Request killed by Azure/GitHub network content filter."
            logger.error(f"API Error: {e}")
            return f"Error: {str(e)}"
        except Exception as e:
            logger.error(f"Error querying model {self.model_name}: {e}")
            return f"Error: {str(e)}"

def main():
    logger.info("Initializing experiment runner...")
    config = load_config()
    data_dir = config['paths']['data_dir']
    
    # Load Prompts
    try:
        prompts_df = load_dataframe(config['paths']['prompts_file'], data_dir=data_dir)
        logger.info(f"Loaded {len(prompts_df)} prompts.")
    except FileNotFoundError:
        logger.error("Prompts file not found. Run generate_prompts.py first.")
        return
        
    # Initialize Model
    logger.info(f"Loading model: {config['evaluation']['active_model']}")
    model = GitHubModelsInterface(
        model_name=config['evaluation']['active_model'],
        api_endpoint=config['evaluation'].get('api_endpoint', 'https://models.inference.ai.azure.com')
    )
    model_name = config['evaluation']['active_model']
    
    results = []
    
    logger.info("Starting sequential execution...")
    # Using tqdm for progress tracking
    for _, row in tqdm(prompts_df.iterrows(), total=len(prompts_df)):
        start_time = time.time()
        
        response_text = model.generate(row['prompt_text'])
        
        results.append({
            "prompt_id": row['prompt_id'],
            "model_name": model_name,
            "response_text": response_text,
            "timestamp": datetime.now().isoformat()
        })
        
    # Save Results
    results_df = pd.DataFrame(results)
    save_dataframe(results_df, config['paths']['results_file'], data_dir=data_dir)
    
    logger.info("Experiments completed successfully.")

if __name__ == "__main__":
    main()
