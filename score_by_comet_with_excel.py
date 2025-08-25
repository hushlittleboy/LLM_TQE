# 导入必要的模块
from comet import download_model, load_from_checkpoint
import argparse
import pandas as pd
import requests

def check_model_exists(model_name: str) -> bool:
    """
    检查模型是否存在于Hugging Face Hub
    :param model_name: 模型名称，例如 "Unbabel/wmt23-cometkiwi-da-xxl"
    :return: 如果模型存在则返回True，否则返回False
    """
    url = f"https://huggingface.co/api/models/{model_name}"
    response = requests.head(url)
    return response.status_code == 200

def load_comet_model(model_name: str):
    """
    下载并加载指定的COMET模型
    :param model_name: 模型名称，例如 "Unbabel/XCOMET-XL"
    :return: 加载的模型
    """
    if not check_model_exists(model_name):
        print(f"Model '{model_name}' does not exist on Hugging Face Hub.")
        return None

    try:
        # 从 Hugging Face Hub 下载模型
        model_path = download_model(model_name)
        # 加载模型
        model = load_from_checkpoint(model_path)
        return model
    except Exception as e:
        print(f"Error loading model '{model_name}': {e}")
        return None

def score_translations(model, data):
    """
    使用指定的COMET模型对翻译进行评分
    :param model: 加载的COMET模型
    :param data: 包含源文本、机器翻译文本和参考文本的字典列表
    :return: 评分结果
    """
    try:
        # 调用预测方法
        model_output = model.predict(data, batch_size=8)
        return model_output
    except Exception as e:
        print(f"Error scoring translations: {e}")
        return None

def process_excel(file_path, model):
    """
    读取Excel文件，逐行评分，并将评分结果写入新列
    :param file_path: Excel文件的路径
    :param model: 加载的COMET模型
    """
    try:
        df = pd.read_excel(file_path)
        scores = []

        for index, row in df.iterrows():
            data = [{
                "src": row['source_text'],
                "mt": row['translated_text'],
                "ref": row['reference_text']
            }]
            model_output = score_translations(model, data)
            if model_output:
                scores.append(model_output.scores[0])
            else:
                scores.append(None)

        df['comet_score'] = scores
        df.to_excel(file_path, index=False)
        print(f"Scoring complete. Results saved to {file_path}")
    except Exception as e:
        print(f"Error processing Excel file: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='COMET Scoring Script')
    parser.add_argument('-m', '--model', type=str, default="Unbabel/wmt22-cometkiwi-da", help='Model name to use for scoring')
    parser.add_argument('-f', '--file', type=str, default=, help='Path to the Excel file containing texts for scoring')
    args = parser.parse_args()

    # 模型名称
    model_name = args.model  # 示例：可以替换为 "Unbabel/wmt23-cometkiwi-da-xxl" 或其他模型

    # 加载模型
    model = load_comet_model(model_name)

    if model:
        # 处理Excel文件
        process_excel(args.file, model)
    else:
        print("Failed to load model. Please check the model name and your internet connection.")