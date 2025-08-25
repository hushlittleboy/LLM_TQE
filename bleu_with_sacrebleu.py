import sacrebleu
import pandas as pd

def tokenize_sentence(sentence):
    """
    Tokenize the input sentence into words.
    """
    return sentence.split()

def compute_length_penalty(c, r):
    """
    Compute the length penalty (BP) for BLEU score.
    """
    if c > r:
        return 1
    else:
        return c / r

def calculate_bleu(reference_sentences, hypothesis_sentences, weights):
    bleu_scores = []

    for idx, (ref_sent, hyp_sent) in enumerate(zip(reference_sentences, hypothesis_sentences), 1):
        ref = tokenize_sentence(ref_sent)
        hyp = tokenize_sentence(hyp_sent)

        ref_str = " ".join(ref)
        hyp_str = " ".join(hyp)

        # 计算 BLEU（逐句）
        bleu = sacrebleu.sentence_bleu(hyp_str, [ref_str], smooth_method='exp')

        # 手动加权
        p_ns = bleu.precisions[:len(weights)]
        weighted_p_ns = [p * w for p, w in zip(p_ns, weights)]
        geo_mean = (sum(weighted_p_ns) / sum(weights)) if sum(weights) > 0 else 0

        # 长度惩罚
        c = len(hyp)
        r = len(ref)
        bp = compute_length_penalty(c, r)

        bleu_score_with_bp = bp * geo_mean
        bleu_scores.append(bleu_score_with_bp)

        print(f"Hypothesis {idx}: {hyp_sent}")
        print(f"BLEU score: {bleu_score_with_bp:.4f} (with length penalty applied)")
        print(f"Number of tokens in reference: {r}")
        print(f"Number of tokens in hypothesis: {c}")
        print("-" * 40)

    return bleu_scores

def process_excel(file_path, weights):
    """
    读取Excel文件，逐行评分，并将评分结果写入新列
    :param file_path: Excel文件的路径
    :param weights: BLEU评分的权重
    """
    df = pd.read_excel(file_path)

    reference_sentences = df['reference_text'].tolist()
    hypothesis_sentences = df['translated_text'].tolist()

    bleu_scores = calculate_bleu(reference_sentences, hypothesis_sentences, weights)

    df['bleu_score'] = bleu_scores
    output_path = file_path.replace('.xlsx', '_bleu_scored.xlsx')
    df.to_excel(output_path, index=False)
    print(f"Scoring complete. Results saved to {output_path}")

if __name__ == "__main__":
    # Define custom weights for 1-gram to 4-gram
    custom_weights = (0.3, 0.3, 0.2, 0.2)

    # Excel文件路径
    excel_file_path = 

    # 处理Excel文件并计算BLEU分数
    process_excel(excel_file_path, custom_weights)