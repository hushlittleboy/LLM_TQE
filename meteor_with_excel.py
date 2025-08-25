import pandas as pd
import nltk
from nltk.translate.meteor_score import meteor_score
from nltk.tokenize import word_tokenize
import os
import logging
from tqdm import tqdm  # 添加进度条支持

# 禁用NLTK下载日志
logging.getLogger('nltk').setLevel(logging.CRITICAL)

class MeteorEvaluator:
    def __init__(self, data_path):
        """初始化评估器并配置NLTK环境"""
        self.nltk_data_path = data_path
        self._setup_nltk()

    def _setup_nltk(self):
        """自动下载和配置NLTK数据"""
        nltk.data.path.append(self.nltk_data_path)
        packages = ['punkt', 'wordnet', 'omw-1.4']
        for pkg in packages:
            try:
                nltk.data.find(f'tokenizers/{pkg}')
            except LookupError:
                nltk.download(pkg, download_dir=self.nltk_data_path, quiet=True)

    def _tokenize(self, sentence):
        """改进的分词函数，带错误重试机制"""
        if not isinstance(sentence, str) or len(sentence.strip()) == 0:
            return []

        for _ in range(2):  # 重试机制
            try:
                return word_tokenize(sentence.lower())
            except LookupError:
                self._setup_nltk()
        return []

    def calculate_row_meteor(self, reference, candidate):
        """单行METEOR评分计算"""
        ref_tokens = self._tokenize(reference)
        can_tokens = self._tokenize(candidate)

        if not ref_tokens or not can_tokens:
            return None

        try:
            return meteor_score(
                [ref_tokens],
                can_tokens,
                alpha=0.85,
                beta=5,
                gamma=0.5
            )
        except Exception as e:
            print(f"计算错误: {str(e)}")
            return None


def main():
    # 配置路径（根据实际修改）
    nltk_data_path =
    input_file =  # 输入文件路径
    output_file =  # 输出文件路径

    # 初始化评估器
    evaluator = MeteorEvaluator(nltk_data_path)

    try:
        # 读取Excel文件
        df = pd.read_excel(input_file, engine='openpyxl')

        # 检查必要列是否存在
        required_columns = ['reference_text', 'translated_text']
        if not all(col in df.columns for col in required_columns):
            missing = [col for col in required_columns if col not in df.columns]
            raise ValueError(f"缺少必要列: {missing}")

        # 批量计算评分
        scores = []
        for _, row in tqdm(df.iterrows(), total=len(df), desc="处理进度"):
            try:
                score = evaluator.calculate_row_meteor(
                    row['reference_text'],
                    row['translated_text']
                )
                scores.append(round(score, 4) if score else None)
            except Exception as e:
                print(f"行 {_ + 1} 处理失败: {str(e)}")
                scores.append(None)

        # 添加结果列
        df['METEOR_Score'] = scores

        # 保存结果
        df.to_excel(output_file, index=False, engine='openpyxl')
        print(f"\n处理完成！结果已保存至: {output_file}")

        # 显示统计信息
        valid_scores = [s for s in scores if s is not None]
        if valid_scores:
            print(f"\n统计摘要：")
            print(f"平均分: {sum(valid_scores) / len(valid_scores):.4f}")
            print(f"最高分: {max(valid_scores):.4f}")
            print(f"最低分: {min(valid_scores):.4f}")
            print(f"有效样本数: {len(valid_scores)}/{len(df)}")

    except Exception as e:
        print(f"程序运行失败: {str(e)}")


if __name__ == "__main__":
    main()
