from transformers import pipeline
from utils import chunk_text
from config import MODELS_DIR
import warnings

# Suppress tokenizer warnings
warnings.filterwarnings("ignore", category=UserWarning)


def summarize_transcript(
    text: str, 
    model_name: str = "sshleifer/distilbart-cnn-12-6", 
    device: str = "cpu",
    detail_level: str = "detailed"
) -> str:
    """
    Summarize transcript using offline transformer model
    
    Args:
        text: Transcript text to summarize
        model_name: Hugging Face model name
        device: Device to use (cpu or cuda)
        detail_level: Summary detail level - "concise", "balanced", or "detailed"
        
    Returns:
        Summary text
        
    Raises:
        ValueError: If text is empty
        RuntimeError: If summarization fails
    """
    if not text or not text.strip():
        raise ValueError("Cannot summarize empty text")
    
    # Configure summary length based on detail level
    length_configs = {
        "concise": {
            "chunk_max": 120,
            "chunk_min": 30,
            "final_max": 200,
            "final_min": 60,
            "combine_threshold": 400
        },
        "balanced": {
            "chunk_max": 200,
            "chunk_min": 60,
            "final_max": 350,
            "final_min": 100,
            "combine_threshold": 600
        },
        "detailed": {
            "chunk_max": 350,
            "chunk_min": 100,
            "final_max": 600,
            "final_min": 200,
            "combine_threshold": 1000
        }
    }
    
    config = length_configs.get(detail_level, length_configs["detailed"])
    
    try:
        print(f"Loading summarization model: {model_name}")
        print(f"Detail level: {detail_level.upper()} (max {config['final_max']} tokens)")
        
        # Create summarization pipeline
        summarizer = pipeline(
            "summarization",
            model=model_name,
            device=0 if device == "cuda" else -1,
            model_kwargs={"cache_dir": MODELS_DIR}
        )
        
        # Break transcript into manageable chunks
        # Most models have a max token limit (typically 1024 tokens)
        chunks = chunk_text(text, max_chars=3000)
        print(f"Processing {len(chunks)} chunk(s) of text...")
        
        partial_summaries = []
        
        for i, chunk in enumerate(chunks, 1):
            print(f"  Summarizing chunk {i}/{len(chunks)}...")
            try:
                result = summarizer(
                    chunk, 
                    max_length=config["chunk_max"], 
                    min_length=config["chunk_min"], 
                    do_sample=False,
                    truncation=True
                )
                summary_text = result[0]["summary_text"]
                partial_summaries.append(summary_text.strip())
            except Exception as e:
                print(f"  Warning: Failed to summarize chunk {i}: {e}")
                continue
        
        if not partial_summaries:
            raise RuntimeError("Failed to generate any summaries")
        
        # If only one chunk, return it directly
        if len(partial_summaries) == 1:
            return partial_summaries[0]
        
        # If multiple chunks, combine and summarize again
        print("  Creating final summary from all chunks...")
        combined = " ".join(partial_summaries)
        
        # If combined summary is short enough, return it
        if len(combined) < config["combine_threshold"]:
            return combined
        
        # Otherwise, do a final summarization pass
        try:
            final_result = summarizer(
                combined, 
                max_length=config["final_max"], 
                min_length=config["final_min"], 
                do_sample=False,
                truncation=True
            )
            return final_result[0]["summary_text"]
        except Exception:
            # If final summarization fails, return combined summaries
            return combined
            
    except Exception as e:
        raise RuntimeError(f"Summarization failed: {str(e)}")

