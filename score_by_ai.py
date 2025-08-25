import pandas as pd
import time

from markdown_it.rules_block import reference
from tqdm import tqdm  # Progress bar display
from openai import OpenAI

class DeepSeekEvaluator:
    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    def evaluate_translation(self, source_text, translated_text,retries=3, timeout=240):
        """
        Evaluate translation quality using DeepSeek API.
        Returns: Full response content
        """
        prompt = f"""

"""
        for attempt in range(retries):
            try:
                response = self.client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[{"role": "user", "content": prompt}],
                    stream=False,
                    timeout=timeout  # Set timeout
                )

                full_response_content = response.choices[0].message.content.strip()
                return full_response_content

            except Exception as e:
                print(f"Request failed (attempt {attempt + 1}/{retries}): {str(e)}")
                time.sleep(2 ** attempt)  # Exponential backoff

        # If all retries fail
        print(f"All {retries} attempts failed.")
        return None

def main():
    # Initialize evaluator with API key
    api_key = ""
    evaluator = DeepSeekEvaluator(api_key=api_key)
    # Read data (example file format)
    df = pd.read_excel(r)

    # Evaluate in batch
    responses = []
    for _, row in tqdm(df.iterrows(), total=len(df)):
        response_content = evaluator.evaluate_translation(
            row['source_text'],
            row['translated_text'],
            #row['reference_text'],
        )
        responses.append(response_content)
        time.sleep(1)  # Control request frequency

    # Save results
    df['DeepSeek响应内容'] = responses
    df.to_excel("评估结果_LLM_few-shots.xlsx", index=False)
    print("Evaluation completed! Results saved to 评估结果_LLM_few-shots.xlsx")

if __name__ == "__main__":
    main()