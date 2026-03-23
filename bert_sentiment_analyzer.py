# """
# BERT / Transformer-based Sentiment Analyzer
# Real models instead of random mock values
# """

# import pandas as pd
# from typing import List, Optional
# import logging
# from transformers import pipeline
# import torch

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# class BERTSentimentAnalyzer:
#     """
#     Uses real pre-trained transformer models for sentiment analysis.
#     Supports batch processing and multiple model choices.
#     """

#     SUPPORTED_MODELS = {
#         'distilbert': 'distilbert-base-uncased-finetuned-sst-2-english',   # fast + good
#         'roberta':    'cardiffnlp/twitter-roberta-base-sentiment-latest',  # strong on short text/news
#         'bert':       'nlptown/bert-base-multilingual-uncased-sentiment',  # multilingual fallback
#         'tiny':       'mrm8488/t5-base-finetuned-emotion',                 # very small & fast (emotion-like)
#     }

#     def __init__(
#         self,
#         model_name: str = 'distilbert',   # key from SUPPORTED_MODELS
#         device: Optional[int] = None      # None=auto (GPU if available, else CPU)
#     ):
#         if model_name not in self.SUPPORTED_MODELS:
#             raise ValueError(f"Unknown model {model_name}. Choose from: {list(self.SUPPORTED_MODELS.keys())}")

#         self.model_key = model_name
#         self.hf_model = self.SUPPORTED_MODELS[model_name]

#         logger.info(f"Loading sentiment pipeline: {self.hf_model}")

#         # Auto device selection (GPU preferred)
#         if device is None:
#             device = 0 if torch.cuda.is_available() else -1  # -1 = CPU

#         try:
#             self.pipeline = pipeline(
#                 "sentiment-analysis",
#                 model=self.hf_model,
#                 tokenizer=self.hf_model,
#                 device=device,
#                 batch_size=16,           # adjust according to RAM
#                 truncation=True,
#                 max_length=512
#             )
#             self.is_loaded = True
#             logger.info(f"Model loaded successfully on device: {'GPU' if device >= 0 else 'CPU'}")
#         except Exception as e:
#             logger.error(f"Failed to load model: {str(e)}")
#             self.is_loaded = False
#             self.pipeline = None

#     def analyze_text(self, text: str) -> dict:
#         """Single text prediction"""
#         if not self.is_loaded or not self.pipeline:
#             return {"label": "ERROR", "score": 0.0, "error": "Model not loaded"}

#         if not text or not isinstance(text, str) or len(text.strip()) == 0:
#             return {"label": "NEUTRAL", "score": 0.0}

#         try:
#             result = self.pipeline(text, truncation=True, max_length=512)[0]
#             label = result['label']
#             score = result['score']

#             # Normalize label to common scheme
#             if label in ["POSITIVE", "positive", "LABEL_1", "4 stars", "5 stars"]:
#                 final_label = "Positive"
#                 confidence = score
#             elif label in ["NEGATIVE", "negative", "LABEL_0", "1 star", "2 stars"]:
#                 final_label = "Negative"
#                 confidence = score
#             else:
#                 final_label = "Neutral"
#                 confidence = score

#             return {
#                 "label": final_label,
#                 "score": round(float(confidence if final_label != "Neutral" else 0.0), 4),
#                 "raw_model_output": result
#             }
#         except Exception as e:
#             logger.warning(f"Prediction failed for text: {str(e)}")
#             return {"label": "ERROR", "score": 0.0, "error": str(e)}

#     def analyze_dataframe(
#         self,
#         df: pd.DataFrame,
#         text_column: str = 'title',
#         batch_size: int = 32,
#         progress_bar: bool = True
#     ) -> pd.DataFrame:
#         """
#         Analyze entire DataFrame column in batches
#         Adds columns: bert_sentiment, bert_score
#         """
#         if not self.is_loaded:
#             logger.error("Cannot analyze: model failed to load")
#             df['bert_sentiment'] = "ERROR"
#             df['bert_score'] = 0.0
#             return df

#         texts = df[text_column].fillna("").astype(str).tolist()
#         results = []

#         # Process in batches
#         for i in range(0, len(texts), batch_size):
#             batch = texts[i:i + batch_size]
#             try:
#                 batch_results = self.pipeline(
#                     batch,
#                     truncation=True,
#                     max_length=512,
#                     padding=True
#                 )
#                 for res in batch_results:
#                     label = res['label']
#                     score = res['score']

#                     if label.upper() in ["POSITIVE", "LABEL_1"]:
#                         final = "Positive"
#                         conf = score
#                     elif label.upper() in ["NEGATIVE", "LABEL_0"]:
#                         final = "Negative"
#                         conf = score
#                     else:
#                         final = "Neutral"
#                         conf = 0.0

#                     results.append({"label": final, "score": round(float(conf), 4)})
#             except Exception as e:
#                 logger.warning(f"Batch failed: {str(e)}")
#                 results.extend([{"label": "ERROR", "score": 0.0}] * len(batch))

#         # Add to DataFrame
#         result_df = pd.DataFrame(results)
#         df['bert_sentiment'] = result_df['label']
#         df['bert_score'] = result_df['score']

#         pos = (df['bert_sentiment'] == "Positive").sum()
#         neg = (df['bert_sentiment'] == "Negative").sum()
#         neu = (df['bert_sentiment'] == "Neutral").sum()
#         logger.info(f"Completed: Positive={pos}, Negative={neg}, Neutral={neu}")

#         return df


# # ──────────────────────────────────────────────
# #   Quick test when run directly
# # ──────────────────────────────────────────────

# if __name__ == "__main__":
#     sample_texts = [
#         "AI will revolutionize healthcare and save millions of lives",
#         "New study shows AI is causing massive job losses worldwide",
#         "Artificial intelligence conference happening next month",
#         "Climate models predict catastrophic warming by 2050"
#     ]

#     analyzer = BERTSentimentAnalyzer(model_name='distilbert')  # or 'roberta'

#     print("\nTesting single texts:")
#     for txt in sample_texts:
#         res = analyzer.analyze_text(txt)
#         print(f"Text: {txt[:60]}...")
#         print(f" → {res['label']} (score: {res['score']:.4f})\n")

#     # Test DataFrame mode
#     import pandas as pd
#     df = pd.DataFrame({"title": sample_texts})
#     df_analyzed = analyzer.analyze_dataframe(df)
#     print(df_analyzed[['title', 'bert_sentiment', 'bert_score']])
"""
BERT Sentiment Analyzer - PyTorch Only Version
No TensorFlow/Keras required - uses pure PyTorch
"""

import pandas as pd
from typing import List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BERTSentimentAnalyzer:
    """
    Pure PyTorch BERT sentiment analyzer
    No TensorFlow/Keras dependencies
    """

    SUPPORTED_MODELS = {
        'distilbert': 'distilbert-base-uncased-finetuned-sst-2-english',
        'roberta': 'cardiffnlp/twitter-roberta-base-sentiment-latest',
        'finbert': 'ProsusAI/finbert',
    }

    def __init__(self, model_name: str = 'distilbert', device: Optional[int] = None):
        if model_name not in self.SUPPORTED_MODELS:
            raise ValueError(f"Unknown model {model_name}. Choose from: {list(self.SUPPORTED_MODELS.keys())}")

        self.model_key = model_name
        self.hf_model = self.SUPPORTED_MODELS[model_name]

        logger.info(f"Loading sentiment pipeline: {self.hf_model}")

        try:
            # Import PyTorch transformers
            from transformers import pipeline
            import torch
            
            # Set PyTorch backend explicitly
            import os
            os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
            
            # Auto device selection
            if device is None:
                device = 0 if torch.cuda.is_available() else -1  # -1 = CPU

            # Create pipeline with PyTorch backend
            self.pipeline = pipeline(
                "sentiment-analysis",
                model=self.hf_model,
                device=device,
                framework="pt",  # Force PyTorch framework
                truncation=True,
                max_length=512
            )
            
            self.is_loaded = True
            device_name = 'GPU' if device >= 0 else 'CPU'
            logger.info(f"✅ Model loaded successfully on {device_name} (PyTorch)")
            
        except Exception as e:
            logger.error(f"❌ Failed to load model: {str(e)}")
            self.is_loaded = False
            self.pipeline = None

    def analyze_text(self, text: str) -> dict:
        """Single text prediction"""
        if not self.is_loaded or not self.pipeline:
            return {"label": "ERROR", "score": 0.0, "error": "Model not loaded"}

        if not text or not isinstance(text, str) or len(text.strip()) == 0:
            return {"label": "Neutral", "score": 0.0}

        try:
            result = self.pipeline(text, truncation=True, max_length=512)[0]
            label = result['label']
            score = result['score']

            # Normalize label to common scheme
            label_upper = str(label).upper()
            
            if any(x in label_upper for x in ["POSITIVE", "LABEL_1", "POS", "4 STARS", "5 STARS"]):
                final_label = "Positive"
                confidence = score
            elif any(x in label_upper for x in ["NEGATIVE", "LABEL_0", "NEG", "1 STAR", "2 STARS"]):
                final_label = "Negative"
                confidence = score
            else:
                final_label = "Neutral"
                confidence = score

            return {
                "label": final_label,
                "score": round(float(confidence), 4),
                "raw_model_output": result
            }
        except Exception as e:
            logger.warning(f"Prediction failed: {str(e)}")
            return {"label": "ERROR", "score": 0.0, "error": str(e)}

    def analyze_dataframe(
        self,
        df: pd.DataFrame,
        text_column: str = 'title',
        batch_size: int = 8,
        progress_bar: bool = False
    ) -> pd.DataFrame:
        """
        Analyze entire DataFrame column in batches
        """
        if not self.is_loaded:
            logger.error("Cannot analyze: model failed to load")
            df['bert_sentiment'] = "ERROR"
            df['bert_score'] = 0.0
            return df

        texts = df[text_column].fillna("").astype(str).tolist()
        results = []

        logger.info(f"Analyzing {len(texts)} texts in batches of {batch_size}...")

        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            if progress_bar:
                progress = (i + len(batch)) / len(texts) * 100
                logger.info(f"Progress: {progress:.1f}%")
            
            try:
                batch_results = self.pipeline(
                    batch,
                    truncation=True,
                    max_length=512,
                    padding=True
                )
                
                for res in batch_results:
                    label = str(res['label']).upper()
                    score = res['score']

                    if any(x in label for x in ["POSITIVE", "LABEL_1", "POS"]):
                        final = "Positive"
                        conf = score
                    elif any(x in label for x in ["NEGATIVE", "LABEL_0", "NEG"]):
                        final = "Negative"
                        conf = score
                    else:
                        final = "Neutral"
                        conf = score

                    results.append({"label": final, "score": round(float(conf), 4)})
                    
            except Exception as e:
                logger.warning(f"Batch failed: {str(e)}")
                results.extend([{"label": "ERROR", "score": 0.0}] * len(batch))

        # Add to DataFrame
        result_df = pd.DataFrame(results)
        df['bert_sentiment'] = result_df['label']
        df['bert_score'] = result_df['score']

        pos = (df['bert_sentiment'] == "Positive").sum()
        neg = (df['bert_sentiment'] == "Negative").sum()
        neu = (df['bert_sentiment'] == "Neutral").sum()
        err = (df['bert_sentiment'] == "ERROR").sum()
        
        logger.info(f"✅ Completed: Positive={pos}, Negative={neg}, Neutral={neu}, Errors={err}")

        return df


# Test function
if __name__ == "__main__":
    print("Testing PyTorch BERT Sentiment Analyzer\n")
    
    try:
        analyzer = BERTSentimentAnalyzer(model_name='distilbert')
        
        if analyzer.is_loaded:
            print("✅ Model loaded successfully!\n")
            
            # Test samples
            samples = [
                "This is amazing news! AI will revolutionize healthcare.",
                "Terrible disaster causes widespread damage and loss.",
                "The conference will be held next month.",
            ]
            
            print("Testing individual texts:")
            for text in samples:
                result = analyzer.analyze_text(text)
                print(f"Text: {text[:50]}...")
                print(f"  → {result['label']} (score: {result['score']:.4f})\n")
            
            # Test DataFrame
            print("Testing DataFrame mode:")
            df = pd.DataFrame({"title": samples})
            df = analyzer.analyze_dataframe(df)
            print(df[['title', 'bert_sentiment', 'bert_score']])
            
        else:
            print("❌ Model failed to load")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()